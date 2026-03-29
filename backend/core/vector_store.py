from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from sentence_transformers import SentenceTransformer
from core.config import QDRANT_URL, QDRANT_API_KEY

client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
)

# Modèle multilingue — gère Français + Arabe + Darija
embedder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

COLLECTION_NAME = "marketing_dz"

def init_collection():
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE,
            )
        )
        print(f"✓ Collection '{COLLECTION_NAME}' créée.")
    else:
        print(f"✓ Collection '{COLLECTION_NAME}' déjà existante.")

def embed(text: str) -> list[float]:
    return embedder.encode(text).tolist()