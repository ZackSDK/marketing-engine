from core.vector_store import client, embedder, COLLECTION_NAME

def retrieve_context(query: str, top_k: int = 4) -> str:
    vector = embedder.encode(query).tolist()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=vector,
        limit=top_k,
    ).points

    if not results:
        return "Aucun contexte disponible."

    context_parts = []
    for r in results:
        texte = r.payload.get("texte", "")
        categorie = r.payload.get("categorie", "")
        context_parts.append(f"[{categorie.upper()}] {texte}")

    return "\n\n".join(context_parts)