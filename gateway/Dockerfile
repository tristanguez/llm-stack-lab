# LiteLLM built from PyPI. Every package is pinned by hash in requirements.txt:
# LiteLLM releases were compromised twice in 2026, so nothing here floats.
FROM python:3.13-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
USER 10001
ENV HOME=/tmp
ENTRYPOINT ["litellm"]
