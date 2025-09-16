# backend/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import numpy as np
import tensorflow as tf
import os, json, random, logging
from typing import List, Dict

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mangabot")

app = FastAPI(title="MangaBot Recommender", version="1.0.0")


MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "mf_model")
CATALOG_PATH = os.path.join(os.path.dirname(__file__), "data", "catalog.json")


if os.path.exists(CATALOG_PATH):
    with open(CATALOG_PATH, "r") as f:
        CATALOG = json.load(f)
else:
    logger.warning("Catalog not found. Using dummy fallback catalog.")
    CATALOG = [
        {"id": i, "title": f"Manga #{i}", "description": "Sample manga entry"}
        for i in range(50)
    ]


model = None
if os.path.exists(MODEL_PATH):
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        logger.info("✅ Model loaded successfully.")
    except Exception as e:
        logger.error(f"⚠️ Failed to load model: {e}")
        model = None
else:
    logger.warning("⚠️ No model found. Falling back to random recommendations.")


class RecRequest(BaseModel):
    user_id: int
    top_k: int = 5

class MangaItem(BaseModel):
    id: int
    title: str
    description: str

class RecResponse(BaseModel):
    user_id: int
    source: str
    recs: List[MangaItem]


def recommend_from_model(user_id: int, top_k: int) -> List[Dict]:
    num_items = len(CATALOG)
    users = np.array([user_id] * num_items, dtype="int32")
    items = np.arange(num_items, dtype="int32")
    preds = model.predict([users, items], verbose=0).flatten()
    idx = np.argsort(preds)[::-1][:top_k]
    return [CATALOG[int(i)] for i in idx]

def recommend_random(top_k: int) -> List[Dict]:
    ids = list(range(len(CATALOG)))
    random.shuffle(ids)
    return [CATALOG[i] for i in ids[:top_k]]


@app.get("/")
def root():
    return {"status": "ok", "message": "Welcome to MangaBot Recommender API"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None, "items": len(CATALOG)}

@app.get("/catalog", response_model=List[MangaItem])
def get_catalog(limit: int = 20):
    return CATALOG[:limit]

@app.post("/recommend", response_model=RecResponse)
def recommend(req: RecRequest):
    try:
        if model:
            recs = recommend_from_model(req.user_id, req.top_k)
            source = "model"
        else:
            recs = recommend_random(req.top_k)
            source = "random_fallback"

        logger.info(f"User {req.user_id} requested top-{req.top_k} recs from {source}")
        return RecResponse(user_id=req.user_id, recs=recs, source=source)

    except Exception as e:
        logger.error(f"Recommendation failed: {e}")
        raise HTTPException(status_code=500, detail="Recommendation failed")

@app.post("/reload_model")
def reload_model():
    """Hot reload the TensorFlow model without restarting server"""
    global model
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        logger.info("✅ Model reloaded successfully.")
        return {"status": "ok", "message": "Model reloaded"}
    except Exception as e:
        logger.error(f"Failed to reload model: {e}")
        raise HTTPException(status_code=500, detail="Model reload failed")
