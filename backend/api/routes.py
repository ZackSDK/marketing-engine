from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agents.strategist import run_strategist

router = APIRouter()

# Schéma du brief — Pydantic valide automatiquement les données
class Brief(BaseModel):
    secteur: str
    ville: str
    cible: str
    budget: int
    objectif: str

@router.post("/strategy")
async def generate_strategy(brief: Brief):
    try:
        result = run_strategist(brief.model_dump())
        return {"success": True, "strategy": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))