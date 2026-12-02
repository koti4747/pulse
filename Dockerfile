# Small, official Python base image (Linux).
FROM python:3.12-slim

WORKDIR /app

# Install dependencies first so Docker can cache this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only what the app needs to run.
COPY pulse/ ./pulse/
COPY scripts/ ./scripts/
COPY sites.txt .

# Default command: generate the status page.
CMD ["python", "scripts/generate_page.py"]
