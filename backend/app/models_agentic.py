from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class ScopeItem(Base):
    __tablename__ = "scope_items"

    id = Column(Integer, primary_key=True, index=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"))
    description = Column(String)
    category = Column(String)

class ProductRecommendation(Base):
    __tablename__ = "product_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"))
    item_id = Column(Integer)
    sku = Column(String)
    spec_match = Column(Float)

class PricingLine(Base):
    __tablename__ = "pricing_lines"

    id = Column(Integer, primary_key=True, index=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"))
    sku = Column(String)
    qty = Column(Integer)
    unit_price = Column(Float)
    line_total = Column(Float)
