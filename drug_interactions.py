import requests
import pandas as pd
import re
import os
from dotenv import load_dotenv
from typing import List, Dict, Optional

class MedicalPrescriptionVerifier:
    def __init__(self, hf_token: str):
        load_dotenv()
        self.hf_token = hf_token
        self.api_url = os.getenv("API_URL")
        self.headers = {"Authorization": f"Bearer {hf_token}"}
        
        # Load sample interaction data
        try:
            self.interactions_df = pd.read_csv('data/sample_interactions.csv')
        except FileNotFoundError:
            # Create basic interaction data if file doesn't exist
            self.interactions_df = pd.DataFrame({
                'drug1': ['aspirin', 'metformin', 'ibuprofen'],
                'drug2': ['warfarin', 'alcohol', 'lisinopril'],
                

                'interaction_description': [
                    'Increased risk of bleeding',
                    'Enhanced hypoglycemic effect',
                    'Reduced antihypertensive effect'
                ],
                'severity': ['HIGH', 'MEDIUM', 'MEDIUM']
            })
    
    def query_granite_model(self, prompt: str) -> str:
        """Query Granite model via Hugging Face API"""
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 200,
                "temperature": 0.3,
                "do_sample": True
            }
        }
        
        try:
            response = requests.post(self.api_url, headers=self.headers, json=payload)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', '').replace(prompt, '').strip()
                return str(result)
            else:
                return f"Error: {response.status_code}"
        except Exception as e:
            return f"Error querying model: {str(e)}"
    
    def extract_drugs_from_text(self, text: str) -> List[str]:
        """Extract drug names using Granite model"""
        prompt = f"""Extract only the medicine/drug names from this prescription text. Return them as a comma-separated list.

Prescription: {text}

Drugs:"""
        
        result = self.query_granite_model(prompt)
        
        # Parse the result and clean drug names
        if result and "Error" not in result:
            drugs = [drug.strip().lower() for drug in result.split(',')]
            drugs = [re.sub(r'\d+\s*mg|\d+\s*ml|\btablet\b|\bcapsule\b', '', drug).strip() 
                    for drug in drugs if drug.strip()]
            return [drug for drug in drugs if len(drug) > 2]
        
        # Fallback: simple regex extraction
        common_drugs = ['aspirin', 'ibuprofen', 'acetaminophen', 'metformin', 'lisinopril', 
                       'simvastatin', 'warfarin', 'atorvastatin', 'omeprazole']
        found_drugs = []
        text_lower = text.lower()
        for drug in common_drugs:
            if drug in text_lower:
                found_drugs.append(drug)
        return found_drugs
    
    def check_drug_interactions(self, drugs: List[str]) -> List[Dict]:
        """Check for drug interactions"""
        interactions = []
        
        for i, drug1 in enumerate(drugs):
            for drug2 in drugs[i+1:]:
                # Check in our database
                interaction = self.interactions_df[
                    ((self.interactions_df['drug1'].str.lower() == drug1.lower()) & 
                     (self.interactions_df['drug2'].str.lower() == drug2.lower())) |
                    ((self.interactions_df['drug1'].str.lower() == drug2.lower()) & 
                     (self.interactions_df['drug2'].str.lower() == drug1.lower()))
                ]
                
                if not interaction.empty:
                    interactions.append({
                        'drug1': drug1,
                        'drug2': drug2,
                        'description': interaction.iloc[0]['interaction_description'],
                        'severity': interaction.iloc[0]['severity']
                    })
        
        return interactions
    
    def analyze_dosage(self, prescription_text: str, patient_age: int) -> Dict:
        """Analyze dosage using Granite model"""
        prompt = f"""Analyze this prescription for a {patient_age}-year-old patient. 
Check if dosages are appropriate and suggest corrections if needed.

Prescription: {prescription_text}

Analysis:"""
        
        analysis = self.query_granite_model(prompt)
        
        return {
            'analysis': analysis,
            'age_group': 'pediatric' if patient_age < 18 else 'adult' if patient_age < 65 else 'geriatric',
            'recommendations': 'Dosage appears appropriate' if 'appropriate' in analysis.lower() else 'Review dosage'
        }
    
    def get_drug_alternatives(self, drug: str) -> List[str]:
        """Get alternative drugs using Granite model"""
        prompt = f"""List 3-5 alternative medications that have similar therapeutic effects to {drug}. 
Provide only the drug names separated by commas.

Alternatives to {drug}:"""
        
        result = self.query_granite_model(prompt)
        
        if result and "Error" not in result:
            alternatives = [alt.strip() for alt in result.split(',')]
            return alternatives[:5]  # Limit to 5 alternatives
        
        # Fallback alternatives
        common_alternatives = {
            'aspirin': ['ibuprofen', 'acetaminophen', 'naproxen'],
            'ibuprofen': ['aspirin', 'naproxen', 'acetaminophen'],
            'metformin': ['glyburide', 'glipizide', 'insulin'],
            'lisinopril': ['losartan', 'enalapril', 'captopril']
        }
        
        return common_alternatives.get(drug.lower(), ['No alternatives found'])