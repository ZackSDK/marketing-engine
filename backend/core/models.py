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
    __tablename__ = "briefs"

    id         = Column(Integer, primary_key=True, index=True)
    secteur    = Column(String(100), nullable=False)
    ville      = Column(String(100), nullable=False)
    cible      = Column(String(200), nullable=False)
    budget     = Column(Integer, nullable=False)
    objectif   = Column(Text, nullable=False)
    strategy   = Column(JSON, nullable=True)
    full_strategy = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner      = relationship("User", back_populates="briefs")

    def __repr__(self):
        return f"<Brief {self.secteur} - {self.ville}>"