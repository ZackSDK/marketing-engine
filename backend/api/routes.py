from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from agents.strategist import run_strategist
from agents.researcher import run_researcher
from agents.copywriter import run_copywriter
from agents.channel_selector import run_channel_selector
from agents.content_planner import run_content_planner
from agents.scheduler import run_scheduler
from agents.chatbot import run_chatbot
from core.database import get_db
from core.crud import create_brief, get_all_briefs, update_full_strategy
from core.models import User, Brief as BriefModel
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

class ChatInput(BaseModel):
    message: str
    conversation_history: list = []
    strategy_context: dict = {}
    brief_context: dict = {}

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
                "nom_business": (
                    (b.full_strategy or {}).get("nom_business") or
                    (b.full_strategy or {}).get("brief", {}).get("nom_business") or
                    b.secteur
                ),
                "secteur": b.secteur,
                "ville": b.ville,
                "cible": b.cible,
                "budget": b.budget,
                "objectif": b.objectif,
                "strategy": b.strategy,
                "full_strategy": b.full_strategy,
                "created_at": b.created_at,
            }
            for b in briefs
        ]
    }

@router.post("/chat")
async def chat(input: ChatInput, _current_user: User = Depends(get_current_user)):
    try:
        result = run_chatbot(
            message=input.message,
            history=input.conversation_history,
            strategy=input.strategy_context,
            brief=input.brief_context,
        )
        return {"success": True, "response": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/research")
async def generate_research(input: ResearchInput):
    try:
        result = run_researcher(input.brief)
        return {"success": True, "research": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.put("/strategy/{brief_id}")
async def save_full_strategy(brief_id: int, input: FullStrategyInput, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        update_full_strategy(db, brief_id, current_user.id, input.full_strategy)
        return {"success": True, "id": brief_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/strategy/{brief_id}")
async def delete_strategy(brief_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    brief = db.query(BriefModel).filter(BriefModel.id == brief_id, BriefModel.user_id == current_user.id).first()
    if not brief:
        raise HTTPException(status_code=404, detail="Stratégie non trouvée")
    try:
        db.delete(brief)
        db.commit()
        return {"success": True, "message": "Stratégie supprimée"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/campaigns")
async def generate_campaign(brief: Brief, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        brief_dict = brief.model_dump()
        
        # Pipeline complet côté backend
        research = run_researcher(brief_dict)
        
        strategy = run_strategist(brief_dict, research)
        saved = create_brief(db, brief_dict, strategy, current_user.id)
        
        channels = run_channel_selector(strategy)
        content_plan = run_content_planner(strategy, channels)
        schedule = run_scheduler(content_plan, channels, strategy)
        # Enrichir la stratégie avec les champs du brief avant le copywriter
        strategy_for_copy = {
            **strategy,
            "nom_business": brief_dict.get("nom_business", ""),
            "produits": brief_dict.get("produits", ""),
        }
        content = run_copywriter(strategy_for_copy)
        
        full_strategy = {
            "nom_business": brief_dict.get("nom_business", ""),
            "secteur": brief_dict.get("secteur", ""),
            "ville": brief_dict.get("ville", ""),
            "research": research,
            "strategy": strategy,
            "channels": channels,
            "content_plan": content_plan,
            "schedule": schedule,
            "content": content
        }
        
        update_full_strategy(db, saved.id, current_user.id, full_strategy)
        
        return {
            "success": True,
            "id": saved.id,
            "results": full_strategy
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    