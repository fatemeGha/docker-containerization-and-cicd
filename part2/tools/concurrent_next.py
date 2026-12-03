
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from urllib.error import HTTPError

URL = "http://localhost:8000"
COUNT = 200
WORKERS = 200

names = [f"next-test-{i:03d}" for i in range(1, COUNT + 1)]


def request(method, path, data=None):
    body = None if data is None else json.dumps(data).encode("utf-8")

    req = Request(
        URL + path,
        data=body,
        method=method,
        headers={"Content-Type": "application/json"}
    )

    try:
        with urlopen(req, timeout=30) as response:
            return response.status, response.read().decode("utf-8")
    except HTTPError as error:
        return error.code, error.read().decode("utf-8")


join_errors = []

for name in names:
    status, body = request("POST", "/join", {"name": name})

    if status != 200:
        join_errors.append((name, status, body))

print(f"Names submitted: {COUNT}")
print(f"Join errors: {len(join_errors)}")


def take_one(_):
    return request("POST", "/next")


with ThreadPoolExecutor(max_workers=WORKERS) as executor:
    results = list(executor.map(take_one, range(COUNT)))


taken_names = [
    body for status, body in results if status == 200
]

errors = [
    (status, body)
    for status, body in results if status != 200
]

counts = Counter(taken_names)

duplicates = {
    name: count for name, count in counts.items() if count > 1
}

missing = sorted(set(names) - set(taken_names))
extra = sorted(set(taken_names) - set(names))


final_status, final_body = request("POST", "/next")

passed = (
    not join_errors
    and len(taken_names) == COUNT
    and not duplicates
    and not missing
    and not extra
    and not errors
    and final_status == 404
    and final_body == "empty"
)

print("\n--- Concurrent NEXT Test ---")
print(f"Successful takes: {len(taken_names)}")
print(f"Duplicate names: {duplicates}")
print(f"Missing names: {missing}")
print(f"Unexpected names: {extra}")
print(f"Errors: {errors}")
print(f"Final response: {final_status} {final_body}")
print(f"PASSED: {passed}")
