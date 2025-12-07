from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from .database import Base

class RFP(Base):
    __tablename__ = "rfps"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    source = Column(String, nullable=True)

    # New fields required by the agent pipeline
    url = Column(String, nullable=True)
    deadline = Column(DateTime, nullable=True)

    # File processing
    file_path = Column(String, nullable=True)
    extracted_text = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)

    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
