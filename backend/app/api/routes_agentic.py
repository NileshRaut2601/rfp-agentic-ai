# backend/app/api/routes_agentic.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from .. import models
from ..agents.orchestrator import MainAgent

router = APIRouter(prefix="/agentic", tags=["Agentic AI"])


@router.get("/run")
def run_agentic_flow(db: Session = Depends(get_db)):
    """
    Main orchestrator call.
    Picks the **latest RFP from DB** → runs Technical + Pricing → returns final output.
    """

    # ✅ PICK LATEST RFP (Fix for "No RFP found in DB")
    rfp = db.query(models.RFP).order_by(models.RFP.id.desc()).first()

    if not rfp:
        raise HTTPException(status_code=404, detail="No RFP found in DB")

    # Create orchestrator
    orchestrator = MainAgent()

    # Run full pipeline
    result = orchestrator.orchestrate(db=db)

    return result
