from qdrant_client import QdrantClient
from qdrant_client.models import PayloadSchemaType
from core.config import QDRANT_URL, QDRANT_API_KEY

client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
client.create_payload_index(
    collection_name='marketing_dz',
    field_name='categorie',
    field_schema=PayloadSchemaType.KEYWORD
)
print('Index créé !')