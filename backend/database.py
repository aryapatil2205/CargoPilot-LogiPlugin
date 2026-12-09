
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    DateTime,
    Text
)

from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime


# ==========================================
# 1. DATABASE CONNECTION
# ==========================================

DATABASE_URL = "sqlite:///./users.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# ==========================================
# 2. DATABASE SESSION
# ==========================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# ==========================================
# 3. SQLALCHEMY BASE
# ==========================================

Base = declarative_base()


# ==========================================
# 4. DOCUMENT DATABASE MODEL
# ==========================================

class Document(Base):

    __tablename__ = "documents"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    shipment_id = Column(
        String,
        index=True
    )

    doc_type = Column(String)

    filename = Column(String)

    file_path = Column(String)

    extracted_text = Column(Text)

    extracted_fields = Column(Text)

    validation_status = Column(String)

    uploaded_by = Column(String)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


# ==========================================
# 5. CREATE DATABASE TABLES
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# 6. DATABASE DEPENDENCY
# ==========================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


print("CargoPilot Database Connected Successfully!")
