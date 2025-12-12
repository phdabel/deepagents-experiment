# api/Dockerfile
FROM python:3.12.7-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

COPY ./src/ /app

COPY ./pyproject.toml /code/pyproject.toml

RUN pip install --upgrade pip

RUN pip install /code/.

RUN pip install --no-cache-dir deepagents

EXPOSE 8000
CMD ["sh", "entrypoint.sh"]