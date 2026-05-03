from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # Relation : un utilisateur peut avoir plusieurs briefs
    briefs = relationship("Brief", back_populates="owner", cascade="all, delete-orphan")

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

    # Relation avec le User
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner      = relationship("User", back_populates="briefs")

    def __repr__(self):
        return f"<Brief {self.secteur} - {self.ville}>"