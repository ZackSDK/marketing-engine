from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from core.config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    connect_args={"sslmode": "require"} if "neon.tech" in DATABASE_URL else {},
    pool_pre_ping=True,        # vérifie la connexion avant chaque requête
    pool_recycle=300,          # recycle les connexions toutes les 5 minutes
    pool_size=5,               # nombre de connexions dans le pool
    max_overflow=10,           # connexions supplémentaires si besoin
)

SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()