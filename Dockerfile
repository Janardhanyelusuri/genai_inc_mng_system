# Stage 1: Build dependencies
FROM python:3.11-slim as builder


WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends build-essential git && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# ✅ Install PyTorch CPU-only (without CUDA)
RUN pip install --no-cache-dir torch==2.9.0 torchvision==0.24.0 -f https://download.pytorch.org/whl/cpu/torch_stable.html

# Remove torch/torchvision from requirements to avoid reinstall
RUN sed -i '/torch/d;/torchvision/d' requirements.txt

RUN pip install --prefix=/install --no-cache-dir -r requirements.txt

COPY . .

# Stage 2: Runtime
FROM python:3.10-slim
WORKDIR /app

COPY --from=builder /install /usr/local
COPY --from=builder /app /app

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
