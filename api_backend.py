from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
from drug_interactions import MedicalPrescriptionVerifier
from dotenv import load_dotenv


app = FastAPI(title="Medical Prescription Verifier", version="1.0.0")

# Initialize the verifier using token from .env
load_dotenv()
HF_TOKEN = os.getenv("HUGGINGFACE_TOKEN")
verifier = MedicalPrescriptionVerifier(HF_TOKEN)

class PrescriptionRequest(BaseModel):
    prescription_text: str
    patient_age: Optional[int] = None

class InteractionResponse(BaseModel):
    drugs_found: List[str]
    interactions: List[dict]
    total_interactions: int

class DosageResponse(BaseModel):
    drugs_found: List[str]
    dosage_analysis: dict
    alternatives: dict

@app.get("/")
async def root():
    return {"message": "Medical Prescription Verifier API"}

@app.post("/check_interactions", response_model=InteractionResponse)
async def check_interactions(request: PrescriptionRequest):
    try:
        drugs = verifier.extract_drugs_from_text(request.prescription_text)
        if not drugs:
            raise HTTPException(status_code=400, detail="No drugs found in prescription")
        
        interactions = verifier.check_drug_interactions(drugs)
        
        return InteractionResponse(
            drugs_found=drugs,
            interactions=interactions,
            total_interactions=len(interactions)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/check_dosage", response_model=DosageResponse)
async def check_dosage(request: PrescriptionRequest):
    try:
        if not request.patient_age:
            raise HTTPException(status_code=400, detail="Patient age is required")
        
        drugs = verifier.extract_drugs_from_text(request.prescription_text)
        if not drugs:
            raise HTTPException(status_code=400, detail="No drugs found in prescription")
        
        dosage_analysis = verifier.analyze_dosage(request.prescription_text, request.patient_age)
        
        # Get alternatives for each drug
        alternatives = {}
        for drug in drugs:
            alternatives[drug] = verifier.get_drug_alternatives(drug)
        
        return DosageResponse(
            drugs_found=drugs,
            dosage_analysis=dosage_analysis,
            alternatives=alternatives
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)