from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# Baza bilan aloqa o'rnatuvchi engine
engine = create_engine(settings.DATABASE_URL)

# Har bir API so'rovi uchun DB sessiyalari yaratuvchi klass
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Modellarimiz meros oladigan asosiy klass (Base)
Base = declarative_base()

# DB Sessiyani xavfsiz ochib-yopish uchun Dependency (Buni routerlarda ishlatamiz)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()