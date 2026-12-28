FROM python:3.12-slim
WORKDIR /app
COPY requirements-full.txt .
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements-full.txt && useradd -m diag && mkdir /cases && chown diag /cases
COPY . .
ENV AUTODIAG_DB=/cases/data.sqlite VECTOR_DB=chroma WORKFLOW=langgraph ANONYMIZED_TELEMETRY=False
USER diag
EXPOSE 8765
CMD ["uvicorn","api:app","--host","0.0.0.0","--port","8765"]
