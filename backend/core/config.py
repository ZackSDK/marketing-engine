# Reload trigger
from dotenv import load_dotenv
import os

load_dotenv(override=True)

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
QDRANT_URL      = os.getenv("QDRANT_URL")
QDRANT_API_KEY  = os.getenv("QDRANT_API_KEY")
DATABASE_URL    = os.getenv("DATABASE_URL")

# Vérification au démarrage
def check_config():
    missing = []
    for name, val in [
        ("MISTRAL_API_KEY", MISTRAL_API_KEY),
        ("QDRANT_URL",      QDRANT_URL),
        ("QDRANT_API_KEY",  QDRANT_API_KEY),
    ]:
        if not val:
            missing.append(name)
    if missing:
        raise EnvironmentError(f"Variables manquantes dans .env : {missing}")