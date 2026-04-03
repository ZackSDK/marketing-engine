from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router
from core.config import check_config
from core.database import engine, Base
from core import models  # 💡 Astuce — importer models pour que
                         # SQLAlchemy connaisse les tables à créer

check_config()

# ⚠️ Important — crée les tables si elles n'existent pas encore
# Inoffensif si elles existent déjà
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Marketing Engine DZ",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/")
def root():
    return {"status": "Marketing Engine is running 🚀"}