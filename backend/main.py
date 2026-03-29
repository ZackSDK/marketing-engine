from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router
from core.config import check_config

# Vérifie la config au démarrage
check_config()

app = FastAPI(
    title="Marketing Engine DZ",
    description="Moteur d'intelligence marketing pour le marché algérien",
    version="0.1.0"
)

# CORS — permet au frontend React de parler au backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # port de Vite
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/")
def root():
    return {"status": "Marketing Engine is running 🚀"}