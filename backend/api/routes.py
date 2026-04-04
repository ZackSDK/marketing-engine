from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from agents.strategist import run_strategist
from core.database import get_db
from core.crud import create_brief, get_all_briefs
from agents.copywriter import run_copywriter
router = APIRouter()

class Brief(BaseModel):
    secteur: str
    ville: str
    cible: str
    budget: int
    objectif: str

@router.post("/strategy")
async def generate_strategy(brief: Brief, db: Session = Depends(get_db)):
    try:
        # 1. Génère la stratégie
        result = run_strategist(brief.model_dump())

        # ⚠️ Important — Depends(get_db) injecte automatiquement
        # la session DB dans la route. FastAPI gère l'ouverture
        # et la fermeture tout seul.
        # 2. Sauvegarde en base
        saved = create_brief(db, brief.model_dump(), result)

        return {
            "success": True,
            "id": saved.id,
            "strategy": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 💡 Astuce — endpoint bonus pour voir l'historique
@router.get("/history")
def get_history(db: Session = Depends(get_db)):
    briefs = get_all_briefs(db)
    return {
        "briefs": [
            {
                "id": b.id,
                "secteur": b.secteur,
                "ville": b.ville,
                "cible": b.cible,
                "budget": b.budget,
                "created_at": b.created_at,
            }
            for b in briefs
        ]
    }
    # 🧠 Concept — on reçoit la stratégie déjà générée
# et on demande au copywriter de créer le contenu
class StrategyInput(BaseModel):
    strategy: dict

@router.post("/copywrite")
async def generate_content(input: StrategyInput, db: Session = Depends(get_db)):
    try:
        # 💡 Astuce — le copywriter travaille depuis la stratégie
        # déjà générée, pas depuis le brief brut
        result = run_copywriter(input.strategy)
        return {"success": True, "content": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))