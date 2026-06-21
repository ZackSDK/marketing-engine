from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PayloadSchemaType
from sentence_transformers import SentenceTransformer
from core.config import QDRANT_URL, QDRANT_API_KEY

client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
)

# Modèle multilingue — chargement différé pour éviter l'épuisement du fichier de pagination Windows
_embedder = None

def _get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return _embedder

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
        
    # Création de l'index de payload : garanti d'être exécuté (idempotent dans Qdrant)
    # Si l'index existe déjà, Qdrant ignorera silencieusement ou mettra à jour.
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name='categorie',
        field_schema=PayloadSchemaType.KEYWORD
    )
    print(f"✓ Index 'categorie' vérifié/créé.")

def embed(text: str) -> list[float]:
    return _get_embedder().encode(text).tolist()

def search(query: str, limit: int = 3, categorie: str = None) -> list[dict]:
    vector = _get_embedder().encode(query).tolist()

    query_filter = None
    if categorie:
        from qdrant_client.models import Filter, FieldCondition, MatchValue
        query_filter = Filter(
            must=[FieldCondition(
                key="categorie",
                match=MatchValue(value=categorie)
            )]
        )

    # Récupère plus de résultats pour reranker
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=vector,
        limit=limit * 3,
        query_filter=query_filter,
    ).points

    # Reranking par score décroissant — Top K sans seuil arbitraire
    results = sorted(results, key=lambda x: x.score, reverse=True)[:limit]

    return [
        {
            "texte": r.payload.get("texte", ""),
            "categorie": r.payload.get("categorie", ""),
            "score": r.score,
        }
        for r in results
    ]