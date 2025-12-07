from pydantic import BaseModel
from typing import Dict, List


class RFPInfo(BaseModel):
    rfp_id: int | None = None
    title: str
    url: str | None = None
    deadline: str | None = None
    raw_text: str | None = None


class ScopeItem(BaseModel):
    item_id: int
    description: str
    quantity: float | None = None
    specs: Dict[str, str]


class ProductCandidate(BaseModel):
    sku_code: str
    sku_name: str
    spec_match: float
    specs: Dict[str, str]


class ProductRecommendation(BaseModel):
    item_id: int
    rfp_item: ScopeItem
    top_candidates: List[ProductCandidate]
    chosen_sku: ProductCandidate | None = None


class PriceLine(BaseModel):
    item_id: int
    sku_code: str
    quantity: float | None = None
    unit_price: float
    material_price: float
    test_price: float
    total_price: float


class FinalRFPResponse(BaseModel):
    """
    This is the big object our /agent/run-demo endpoint will return.
    For now we only fill `rfp`. We'll fill others in later phases.
    """
    rfp: RFPInfo
    scope_items: List[ScopeItem] = []
    product_recommendations: List[ProductRecommendation] = []
    pricing: List[PriceLine] = []
    total_material_price: float = 0.0
    total_test_price: float = 0.0
    grand_total: float = 0.0
