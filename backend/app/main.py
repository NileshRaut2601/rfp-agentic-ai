from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()

from .database import engine, Base
from .api.routes_rfp import router as rfp_router
from .api.routes_agentic import router as agentic_router

# Create DB tables
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------
# INITIALIZE FASTAPI
# ---------------------------------------------------
app = FastAPI(
    title="Agentic AI RFP System",
    description="Backend API for automated RFP discovery, analysis, and response.",
    version="0.1.0",
)

# ---------------------------------------------------
# STATIC FILES (for PDF preview)
# ---------------------------------------------------
app.mount("/uploads", StaticFiles(directory="backend/app/uploads"), name="uploads")

# ---------------------------------------------------
# CORS
# ---------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------
# ROUTES
# ---------------------------------------------------
@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/")
def root():
    return {
        "message": "Welcome to Agentic AI RFP Backend",
        "docs": "/docs",
        "rfp_routes": "/rfp",
        "agentic_routes": "/agentic"
    }

# Attach routers
app.include_router(rfp_router)
app.include_router(agentic_router)
