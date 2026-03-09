from sqlalchemy import create_engine, Column, Integer, String, Date
from sqlalchemy.orm import declarative_base, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./insurance.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class UserPolicy(Base):
    __tablename__ = "policies"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    renewal_date = Column(Date)
    magic_token = Column(String, unique=True, index=True)

Base.metadata.create_all(bind=engine)