from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from agents.strategist import run_strategist
from agents.researcher import run_researcher
from agents.copywriter import run_copywriter
from agents.channel_selector import run_channel_selector
from agents.content_planner import run_content_planner
from agents.scheduler import run_scheduler
from core.database import get_db
from core.crud import create_brief, get_all_briefs, update_brief_strategy
from core.models import User
from api.auth import get_current_user

router = APIRouter()

class Brief(BaseModel):
    secteur: str
    nom_business: str = ""
    type_business: str = ""
    produits: str = ""
    prix_moyen: str = ""
    ville: str
    cible: str
    budget: int
    objectif: str
    situation: str = ""
    reseaux_existants: str = ""
    description: str = ""
class StrategyInput(BaseModel):
    strategy: dict

class ChannelInput(BaseModel):
    strategy: dict

class ContentPlanInput(BaseModel):
    strategy: dict
    channels: dict

class SchedulerInput(BaseModel):
    strategy: dict
    channels: dict
    content_plan: dict

class FullStrategyInput(BaseModel):
    full_strategy: dict

class ResearchInput(BaseModel):
    brief: dict

# Route 1 — Stratégie
@router.post("/strategy")
async def generate_strategy(brief: Brief, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        brief_dict = brief.model_dump()
        research = brief_dict.pop("research", {})
        result = run_strategist(brief_dict, research)
        saved = create_brief(db, brief_dict, result, current_user.id)
        return {"success": True, "id": saved.id, "strategy": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Route 2 — Copywriting
@router.post("/copywrite")
async def generate_content(input: StrategyInput):
    try:
        result = run_copywriter(input.strategy)
        return {"success": True, "content": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Route 3 — Channel Selector
@router.post("/channels")
async def select_channels(input: ChannelInput):
    try:
        result = run_channel_selector(input.strategy)
        return {"success": True, "channels": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Route 4 — Content Planner
@router.post("/content-plan")
async def plan_content(input: ContentPlanInput):
    try:
        result = run_content_planner(input.strategy, input.channels)
        return {"success": True, "content_plan": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Route 5 — Scheduler
@router.post("/schedule")
async def schedule_content(input: SchedulerInput):
    try:
        result = run_scheduler(input.content_plan, input.channels, input.strategy)
        return {"success": True, "schedule": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Route bonus — Historique
@router.get("/history")
def get_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    briefs = get_all_briefs(db, current_user.id)
    return {
        "briefs": [
            {
                "id": b.id,
                "secteur": b.secteur,
                "ville": b.ville,
                "cible": b.cible,
                "budget": b.budget,
                "objectif": b.objectif,
                "strategy": b.strategy,
                "created_at": b.created_at,
            }
            for b in briefs
        ]
    }

@router.post("/research")
async def generate_research(input: ResearchInput):
    try:
        result = run_researcher(input.brief)
        return {"success": True, "research": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))