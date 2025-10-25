import os
from sentence_transformers import SentenceTransformer

# Use local folder by default, or /mnt/models in production
MODEL_PATH = os.getenv("MODEL_PATH", "./models/all-MiniLM-L6-v2")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def load_model():
    if os.path.exists(MODEL_PATH):
        print(f"Loading model from {MODEL_PATH}")
        return SentenceTransformer(MODEL_PATH)
    else:
        print(f"Downloading model {MODEL_NAME}")
        model = SentenceTransformer(MODEL_NAME)
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        model.save(MODEL_PATH)
        print(f"Model saved to {MODEL_PATH}")
        return model

model = load_model()
