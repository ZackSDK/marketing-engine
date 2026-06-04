from sqlalchemy.orm import Session
from core.models import Brief, User

def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, email: str, hashed_password: str) -> User:
    db_user = User(email=email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_brief(db: Session, brief_data: dict, strategy: dict, user_id: int) -> Brief:
    """
    Sauvegarde un brief ET sa stratégie générée pour un utilisateur.
    """
    db_brief = Brief(
        secteur=brief_data["secteur"],
        ville=brief_data["ville"],
        cible=brief_data["cible"],
        budget=brief_data["budget"],
        objectif=brief_data["objectif"],
        strategy=strategy,
        user_id=user_id,
    )
    db.add(db_brief)
    db.commit()

    # 💡 Astuce — refresh recharge l'objet depuis la DB
    # pour récupérer l'id et created_at générés par PostgreSQL
    db.refresh(db_brief)
    return db_brief

def update_brief_strategy(db: Session, brief_id: int, user_id: int, full_strategy: dict) -> Brief | None:
    """
    Met à jour le champ strategy d'un brief avec l'objet complet (channels, content, etc.).
    """
    db_brief = db.query(Brief).filter(Brief.id == brief_id, Brief.user_id == user_id).first()
    if db_brief:
        db_brief.strategy = full_strategy
        db.commit()
        db.refresh(db_brief)
    return db_brief

def get_all_briefs(db: Session, user_id: int, limit: int = 20) -> list[Brief]:
    """
    Récupère les derniers briefs de l'utilisateur.
    """
    return (
        db.query(Brief)
        .filter(Brief.user_id == user_id)
        .order_by(Brief.created_at.desc())
        .limit(limit)
        .all()
    )

def get_brief_by_id(db: Session, brief_id: int) -> Brief | None:
    return db.query(Brief).filter(Brief.id == brief_id).first()

def update_full_strategy(db: Session, brief_id: int, user_id: int, full_strategy: dict) -> Brief | None:
    """
    Sauvegarde le résultat complet (tous les agents) dans full_strategy.
    """
    db_brief = db.query(Brief).filter(Brief.id == brief_id, Brief.user_id == user_id).first()
    if db_brief:
        db_brief.full_strategy = full_strategy
        db.commit()
        db.refresh(db_brief)
    return db_brief