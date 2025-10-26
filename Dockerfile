# Stage 1: Builder
FROM python:3.11-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install setuptools first (fixes metadata issues)
RUN pip install --no-cache-dir setuptools wheel

# Install all dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Reinstall opentelemetry packages to fix metadata
RUN pip install --no-cache-dir --force-reinstall opentelemetry-api==1.20.0 opentelemetry-sdk==1.20.0

# Careful cleanup (preserve dist-info for metadata)
RUN find /usr/local/lib/python3.11/site-packages -type d \( \
    -name tests -o \
    -name test -o \
    -name __pycache__ \
    \) -exec rm -rf {} + 2>/dev/null || true

RUN find /usr/local/lib/python3.11/site-packages -type f \( \
    -name "*.pyc" -o \
    -name "*.pyo" \
    \) -delete

RUN find /usr/local/lib/python3.11/site-packages -type d -name "docs" -exec rm -rf {} + 2>/dev/null || true
RUN find /usr/local/lib/python3.11/site-packages -type d -name "examples" -exec rm -rf {} + 2>/dev/null || true


# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Minimal runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--loop", "asyncio"]