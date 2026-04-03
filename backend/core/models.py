from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from core.database import Base

class Brief(Base):
    # 🧠 Concept — __tablename__ définit le nom de la table dans PostgreSQL
    __tablename__ = "briefs"

    id         = Column(Integer, primary_key=True, index=True)
    secteur    = Column(String(100), nullable=False)
    ville      = Column(String(100), nullable=False)
    cible      = Column(String(200), nullable=False)
    budget     = Column(Integer, nullable=False)
    objectif   = Column(Text, nullable=False)

    # 💡 Astuce — JSON column : stocke la stratégie complète
    # sans avoir à créer 10 colonnes séparées
    strategy   = Column(JSON, nullable=True)

    # 💡 Astuce — server_default=func.now() laisse PostgreSQL
    # gérer la date automatiquement, plus fiable que Python
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<Brief {self.secteur} - {self.ville}>"