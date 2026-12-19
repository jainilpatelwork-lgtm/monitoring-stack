FROM docker.io/library/python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends iputils-ping \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY exporter.py config.json ./
CMD ["python", "exporter.py"]
