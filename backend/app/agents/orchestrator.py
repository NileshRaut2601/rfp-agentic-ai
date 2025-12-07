# backend/app/agents/orchestrator.py

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List, Dict
import logging

from ..models import RFP
from ..agents.technical_agent import TechnicalAgent
from ..agents.pricing_agent import PricingAgent
from ..agents.main_agent import MainAgent as SummaryAgent

logger = logging.getLogger("orchestrator")
logger.setLevel(logging.INFO)


# -------------------------------
# Data Models
# -------------------------------

@dataclass
class RFPInfo:
    rfp_id: int
    title: str
    url: Optional[str]
    deadline: Optional[str]
    raw_text: Optional[str]


@dataclass
class FinalRFPResponse:
    rfp: RFPInfo
    scope_items: List[str]
    pricing_items: List[Dict]
    total_cost: float
    discount: float
    final_price: float


# -------------------------------
# MAIN ORCHESTRATOR ENGINE
# -------------------------------

class MainAgent:

    def orchestrate(self, db):

        # 1️⃣ Get latest RFP from DB
        rfp: RFP = db.query(RFP).order_by(RFP.id.desc()).first()
        if not rfp:
            return {"error": "No RFP found in database"}

        logger.info(f"Loaded RFP ID {rfp.id}: {rfp.title}")

        rfp_info = RFPInfo(
            rfp_id=rfp.id,
            title=rfp.title,
            url=rfp.url,
            deadline=rfp.deadline,
            raw_text=rfp.extracted_text,
        )

        # 2️⃣ Generate AI Summary
        summary_agent = SummaryAgent()
        summary_result = summary_agent.create_summary(rfp.extracted_text or "")
        logger.info(f"Generated summary for RFP {rfp.id}")

        # 3️⃣ Extract scope using Technical Agent
        tech_agent = TechnicalAgent()
        scope_items = tech_agent.extract_scope(rfp.extracted_text)

        # 4️⃣ Generate pricing from AI Pricing Agent
        pricing_agent = PricingAgent()
        pricing_result = pricing_agent.calculate_pricing(scope_items)

        # Handle AI errors safely
        if "error" in pricing_result:
            return {
                "error": "Pricing AI failed",
                "raw_output": pricing_result.get("raw_output")
            }

        # 5️⃣ Build final structured response
        final_response = FinalRFPResponse(
            rfp=rfp_info,
            scope_items=scope_items,
            pricing_items=pricing_result.get("items", []),
            total_cost=pricing_result.get("total_cost", 0),
            discount=pricing_result.get("discount", 0),
            final_price=pricing_result.get("final_price", 0),
        )

        response_dict = final_response.__dict__
        response_dict["summary"] = summary_result

        return response_dict
