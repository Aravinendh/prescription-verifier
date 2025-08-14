from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from drug_interactions import MedicalPrescriptionVerifier
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Medical Prescription Verifier API", 
    version="1.3.0",
    description="AI-powered drug interaction and dosage verification system"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the verifier
load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

if not HF_TOKEN:
    logger.error("❌ HF_TOKEN not found in environment variables")
    raise ValueError("HF_TOKEN environment variable is required")

logger.info("🚀 Initializing Medical Prescription Verifier...")
verifier = MedicalPrescriptionVerifier(HF_TOKEN)
logger.info("✅ Verifier initialized successfully")

class PrescriptionRequest(BaseModel):
    prescription_text: str
    patient_age: Optional[int] = None

class InteractionResponse(BaseModel):
    drugs_found: List[str]
    interactions: List[dict]
    total_interactions: int
    processing_time: Optional[float] = None

class DosageResponse(BaseModel):
    drugs_found: List[str]
    dosage_analysis: dict
    alternatives: dict
    processing_time: Optional[float] = None

@app.get("/")
async def root():
    return {
        "message": "Medical Prescription Verifier API",
        "version": "1.3.0",
        "status": "running",
        "endpoints": {
            "interactions": "/check_interactions",
            "dosage": "/check_dosage",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

@app.post("/check_interactions", response_model=InteractionResponse)
async def check_interactions(request: PrescriptionRequest):
    try:
        import time
        start_time = time.time()
        
        logger.info(f"🔍 Processing interaction check for: {request.prescription_text[:50]}...")
        
        drugs = verifier.extract_drugs_from_text(request.prescription_text)
        if not drugs:
            raise HTTPException(
                status_code=400, 
                detail="No drugs found in prescription text. Please check your input."
            )
        
        interactions = verifier.check_drug_interactions(drugs)
        processing_time = time.time() - start_time
        
        logger.info(f"✅ Found {len(drugs)} drugs and {len(interactions)} interactions in {processing_time:.2f}s")
        
        return InteractionResponse(
            drugs_found=drugs,
            interactions=interactions,
            total_interactions=len(interactions),
            processing_time=processing_time
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in check_interactions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/check_dosage", response_model=DosageResponse)
async def check_dosage(request: PrescriptionRequest):
    try:
        import time
        start_time = time.time()
        
        if not request.patient_age:
            raise HTTPException(
                status_code=400, 
                detail="Patient age is required for dosage verification"
            )
        
        if request.patient_age < 1 or request.patient_age > 120:
            raise HTTPException(
                status_code=400,
                detail="Patient age must be between 1 and 120 years"
            )
        
        logger.info(f"💊 Processing dosage check for {request.patient_age}-year-old patient...")
        
        drugs = verifier.extract_drugs_from_text(request.prescription_text)
        if not drugs:
            raise HTTPException(
                status_code=400, 
                detail="No drugs found in prescription text. Please check your input."
            )
        
        dosage_analysis = verifier.analyze_dosage(request.prescription_text, request.patient_age)
        
        # Get alternatives for each drug
        alternatives = {}
        for drug in drugs:
            alternatives[drug] = verifier.get_drug_alternatives(drug)
        
        processing_time = time.time() - start_time
        
        logger.info(f"✅ Completed dosage analysis in {processing_time:.2f}s")
        
        return DosageResponse(
            drugs_found=drugs,
            dosage_analysis=dosage_analysis,
            alternatives=alternatives,
            processing_time=processing_time
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in check_dosage: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting Medical Prescription Verifier API...")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")