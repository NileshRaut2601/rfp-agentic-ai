# backend/app/api/routes_rfp.py

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.orm import Session
import os
from datetime import datetime
from pydantic import BaseModel

from pypdf import PdfReader
from docx import Document

from ..database import get_db
from .. import models
from ..agents.main_agent import MainAgent

router = APIRouter(prefix="/rfp", tags=["RFP"])


# ---------- RESPONSE MODEL ----------
class RFPResponse(BaseModel):
    id: int
    title: str
    source: str
    file_path: str | None = None
    extracted_text: str | None = None
    uploaded_at: datetime | None = None
    deadline: datetime | None = None
    summary: str | None = None

    class Config:
        from_attributes = True


# ---------- LIST ALL RFPs ----------
@router.get("/", response_model=list[RFPResponse])
def list_rfps(db: Session = Depends(get_db)):
    return db.query(models.RFP).all()


# ---------- GET SINGLE RFP ----------
@router.get("/{rfp_id}", response_model=RFPResponse)
def get_rfp(rfp_id: int, db: Session = Depends(get_db)):
    rfp = db.query(models.RFP).filter(models.RFP.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    return rfp


# ---------- DELETE RFP ----------
@router.delete("/{rfp_id}")
def delete_rfp(rfp_id: int, db: Session = Depends(get_db)):
    rfp = db.query(models.RFP).filter(models.RFP.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    # Delete associated file if it exists
    if rfp.file_path:
        try:
            file_full_path = os.path.join("backend/app", rfp.file_path)
            if os.path.exists(file_full_path):
                os.remove(file_full_path)
        except Exception as e:
            print(f"Warning: Could not delete file {rfp.file_path}: {e}")
    
    # Delete from database
    db.delete(rfp)
    db.commit()
    
    return {"message": "RFP deleted successfully", "id": rfp_id}


# ---------- FREE SUMMARY GENERATOR ----------
def create_simple_summary(text: str):
    """
    Fallback simple summary if AI fails.
    """
    if not text:
        return "No summary available"
    lines = text.strip().split("\n")
    return " ".join(lines[:5])[:600] + "..."


def create_ai_summary(text: str):
    """
    Use AI agent to create intelligent summary.
    Falls back to simple summary if AI fails.
    """
    try:
        agent = MainAgent()
        result = agent.create_summary(text)
        # Return just the summary text for storage
        return result.get("summary_text", create_simple_summary(text))
    except Exception as e:
        print(f"AI summary failed: {e}")
        return create_simple_summary(text)


# ---------- HANDLE UPLOAD ----------
@router.post("/upload")
async def upload_rfp(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    upload_dir = "backend/app/uploads"
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, file.filename)

    # Save file
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    extracted_text = None
    filename = file.filename.lower()

    # Extract PDF text
    if filename.endswith(".pdf"):
        try:
            reader = PdfReader(file_path)
            extracted_text = "\n".join([page.extract_text() or "" for page in reader.pages])
        except Exception as e:
            extracted_text = f"PDF extraction failed: {e}"

    # Extract DOCX text
    elif filename.endswith(".docx"):
        try:
            doc = Document(file_path)
            extracted_text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        except Exception as e:
            extracted_text = f"DOCX extraction failed: {e}"

    # Generate AI-powered summary
    summary_text = create_ai_summary(extracted_text)

    # Save in DB
    new_rfp = models.RFP(
        title=file.filename,
        source="uploaded",
        file_path=file_path.replace("backend/app/", ""),  # fix for static mount
        extracted_text=extracted_text,
        uploaded_at=datetime.utcnow(),
        summary=summary_text,
    )

    db.add(new_rfp)
    db.commit()
    db.refresh(new_rfp)

    return {
        "message": "RFP uploaded successfully",
        "id": new_rfp.id,
        "summary_preview": summary_text[:150]
    }
