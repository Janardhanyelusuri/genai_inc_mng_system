# -------------------------------
# Stage 1: Build Python dependencies
# -------------------------------
FROM python:3.10-slim AS builder

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential git curl && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install PyTorch CPU 2.9.0 properly
RUN pip install --no-cache-dir torch==2.9.0 torchvision==0.24.0 -f https://download.pytorch.org/whl/cpu/torch_stable.html

# Remove torch and torchvision from requirements.txt to avoid reinstalling
RUN sed -i '/torch/d;/torchvision/d' requirements.txt && \
    pip install --prefix=/install --no-cache-dir -r requirements.txt && \
    find /install -name "tests" -type d -exec rm -rf {} + && \
    find /install -name "__pycache__" -type d -exec rm -rf {} +

COPY . .

# -------------------------------
# Stage 2: Runtime image
# -------------------------------
FROM python:3.10-slim

WORKDIR /app

COPY --from=builder /install /usr/local
COPY --from=builder /app /app

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
