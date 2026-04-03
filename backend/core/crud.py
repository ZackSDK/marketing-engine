from sqlalchemy.orm import Session
from core.models import Brief

def create_brief(db: Session, brief_data: dict, strategy: dict) -> Brief:
    """
    Sauvegarde un brief ET sa stratégie générée en une seule opération.
    """
    db_brief = Brief(
        secteur=brief_data["secteur"],
        ville=brief_data["ville"],
        cible=brief_data["cible"],
        budget=brief_data["budget"],
        objectif=brief_data["objectif"],
        strategy=strategy,
    )
    db.add(db_brief)
    db.commit()

    # 💡 Astuce — refresh recharge l'objet depuis la DB
    # pour récupérer l'id et created_at générés par PostgreSQL
    db.refresh(db_brief)
    return db_brief

def get_all_briefs(db: Session, limit: int = 20) -> list[Brief]:
    """
    Récupère les derniers briefs, du plus récent au plus ancien.
    """
    return (
        db.query(Brief)
        .order_by(Brief.created_at.desc())
        .limit(limit)
        .all()
    )

def get_brief_by_id(db: Session, brief_id: int) -> Brief | None:
    return db.query(Brief).filter(Brief.id == brief_id).first()