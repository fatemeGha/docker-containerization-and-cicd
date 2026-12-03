
FROM python:3.12-slim

WORKDIR /app

ENV PORT=8000
ENV DATA_DIR=/data

COPY app ./app

RUN mkdir -p /data

EXPOSE 8000

CMD ["python", "-m", "app.server"]
