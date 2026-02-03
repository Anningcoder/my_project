from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./risk.db"

# Create the engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Create a configured "Session" class
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=True)

# Base class for models
Base = declarative_base()

# User model
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100))
    phish_clicks = Column(Integer)
    training_score = Column(Integer)
    mfa_enabled = Column(Boolean)
    risk_score = Column(Integer)
    risk_level = Column(String(20))

# Create tables
Base.metadata.create_all(bind=engine)
