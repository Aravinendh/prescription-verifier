import requests
import pandas as pd
import re
import os
from dotenv import load_dotenv
from typing import List, Dict, Optional
import time

class MedicalPrescriptionVerifier:
    def __init__(self, hf_token: str):
        load_dotenv()
        self.hf_token = hf_token
        self.api_url = os.getenv("API_URL", "https://api-inference.huggingface.co/models/ibm-granite/granite-3.0-8b-instruct")
        self.headers = {"Authorization": f"Bearer {hf_token}"}
        
        # Load sample interaction data
        try:
            self.interactions_df = pd.read_csv('data/sample_interactions.csv')
            print(f"✅ Loaded {len(self.interactions_df)} drug interactions from CSV")
        except FileNotFoundError:
            print("⚠️ CSV file not found, using basic interaction data")
            # Create basic interaction data if file doesn't exist
            self.interactions_df = pd.DataFrame({
                'drug1': ['aspirin', 'metformin', 'ibuprofen', 'warfarin', 'simvastatin'],
                'drug2': ['warfarin', 'alcohol', 'lisinopril', 'ginkgo', 'grapefruit'],
                'interaction_description': [
                    'Increased risk of bleeding due to combined anticoagulant effects',
                    'Enhanced hypoglycemic effect leading to dangerous blood sugar drops',
                    'Reduced antihypertensive effect and possible kidney damage',
                    'Increased bleeding risk',
                    'Increased risk of muscle toxicity and rhabdomyolysis'
                ],
                'severity': ['HIGH', 'MEDIUM', 'MEDIUM', 'MEDIUM', 'HIGH']
            })
    
    def query_granite_model(self, prompt: str, max_retries: int = 3) -> str:
        """Query Granite model via Hugging Face API with retry logic"""
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 150,
                "temperature": 0.3,
                "do_sample": True,
                "return_full_text": False
            }
        }
        
        for attempt in range(max_retries):
            try:
                print(f"🔄 API Request attempt {attempt + 1}/{max_retries}")
                print(f"📡 Calling: {self.api_url}")
                
                response = requests.post(
                    self.api_url, 
                    headers=self.headers, 
                    json=payload,
                    timeout=30
                )
                
                print(f"📊 Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    if isinstance(result, list) and len(result) > 0:
                        generated_text = result[0].get('generated_text', '').strip()
                        # Remove the original prompt if it's included
                        if prompt in generated_text:
                            generated_text = generated_text.replace(prompt, '').strip()
                        return generated_text
                    return str(result)
                elif response.status_code == 503:
                    print("⏳ Model loading, waiting 10 seconds...")
                    time.sleep(10)
                    continue
                elif response.status_code == 401:
                    return "❌ Authentication error. Check your Hugging Face token."
                elif response.status_code == 404:
                    return "❌ Model not found. Trying fallback analysis."
                else:
                    print(f"❌ API Error: {response.status_code} - {response.text}")
                    return f"API Error: {response.status_code}"
                    
            except requests.exceptions.Timeout:
                print("⏰ Request timed out")
                if attempt < max_retries - 1:
                    time.sleep(5)
                    continue
                return "❌ Request timed out. Using fallback analysis."
            except Exception as e:
                print(f"❌ Exception: {str(e)}")
                return f"Error: {str(e)}"
        
        return "❌ All retry attempts failed. Using fallback analysis."
    
    def extract_drugs_from_text(self, text: str) -> List[str]:
        """Extract drug names using AI model with robust fallback"""
        print(f"🔍 Extracting drugs from: {text[:100]}...")
        
        # Enhanced prompt for better drug extraction
        prompt = f"""Extract medicine names from this text. List only drug names, separated by commas:

Text: {text}

Medicine names:"""
        
        result = self.query_granite_model(prompt)
        print(f"🤖 AI Response: {result}")
        
        # Parse AI result
        if result and not any(error in result for error in ["Error", "❌", "API Error"]):
            try:
                drugs = [drug.strip().lower() for drug in result.split(',')]
                drugs = [re.sub(r'\d+\s*mg|\d+\s*ml|\btablet\b|\bcapsule\b|\bdaily\b|\btwice\b', '', drug).strip() 
                        for drug in drugs if drug.strip()]
                drugs = [drug for drug in drugs if len(drug) > 2 and drug.isalpha()]
                if drugs:
                    print(f"✅ AI extracted: {drugs}")
                    return drugs
            except Exception as e:
                print(f"⚠️ Error parsing AI result: {e}")
        
        # Enhanced fallback: regex + known drug list
        print("🔄 Using fallback drug extraction...")
        text_lower = text.lower()
        
        # Extended list of common drugs
        common_drugs = [
            'aspirin', 'ibuprofen', 'acetaminophen', 'metformin', 'lisinopril', 
            'simvastatin', 'warfarin', 'atorvastatin', 'omeprazole', 'amlodipine',
            'furosemide', 'digoxin', 'lithium', 'phenytoin', 'prednisone',
            'tramadol', 'sertraline', 'insulin', 'ciprofloxacin', 'amiodarone',
            'ginkgo', 'garlic', 'ginseng', 'st-johns-wort', 'green-tea'
        ]
        
        found_drugs = []
        for drug in common_drugs:
            drug_pattern = r'\b' + re.escape(drug.replace('-', r'[\s\-]')) + r'\b'
            if re.search(drug_pattern, text_lower):
                found_drugs.append(drug)
        
        print(f"✅ Fallback extracted: {found_drugs}")
        return found_drugs
    
    def check_drug_interactions(self, drugs: List[str]) -> List[Dict]:
        """Check for drug interactions with improved matching"""
        print(f"🔍 Checking interactions for: {drugs}")
        interactions = []
        
        for i, drug1 in enumerate(drugs):
            for drug2 in drugs[i+1:]:
                # Direct match
                interaction = self.interactions_df[
                    ((self.interactions_df['drug1'].str.lower() == drug1.lower()) & 
                     (self.interactions_df['drug2'].str.lower() == drug2.lower())) |
                    ((self.interactions_df['drug1'].str.lower() == drug2.lower()) & 
                     (self.interactions_df['drug2'].str.lower() == drug1.lower()))
                ]
                
                # Partial match for compound names
                if interaction.empty:
                    interaction = self.interactions_df[
                        (self.interactions_df['drug1'].str.contains(drug1, case=False, na=False) & 
                         self.interactions_df['drug2'].str.contains(drug2, case=False, na=False)) |
                        (self.interactions_df['drug1'].str.contains(drug2, case=False, na=False) & 
                         self.interactions_df['drug2'].str.contains(drug1, case=False, na=False))
                    ]
                
                if not interaction.empty:
                    interactions.append({
                        'drug1': drug1,
                        'drug2': drug2,
                        'description': interaction.iloc[0]['interaction_description'],
                        'severity': interaction.iloc[0]['severity']
                    })
                    print(f"⚠️ Found interaction: {drug1} + {drug2} = {interaction.iloc[0]['severity']}")
        
        print(f"📊 Total interactions found: {len(interactions)}")
        return interactions
    
    def analyze_dosage_fallback(self, prescription_text: str, patient_age: int) -> Dict:
        """Fallback dosage analysis when AI fails"""
        age_group = 'pediatric' if patient_age < 18 else 'adult' if patient_age < 65 else 'geriatric'
        
        # Basic age-based recommendations
        recommendations = {
            'pediatric': "Pediatric patients require weight-based dosing calculations. Monitor for age-appropriate side effects.",
            'adult': "Standard adult dosing protocols apply. Monitor for therapeutic effectiveness and adverse reactions.",
            'geriatric': "Consider dose reduction due to decreased metabolism. Monitor kidney and liver function."
        }
        
        analysis = f"""
Dosage Analysis for {age_group.title()} Patient (Age: {patient_age})

Key Considerations:
- {recommendations[age_group]}
- Regular monitoring recommended
- Consider drug interactions and comorbidities
- Adjust doses based on clinical response

Prescription: {prescription_text[:100]}...
        """.strip()
        
        return {
            'analysis': analysis,
            'age_group': age_group,
            'recommendations': recommendations[age_group]
        }
    
    def analyze_dosage(self, prescription_text: str, patient_age: int) -> Dict:
        """Analyze dosage using AI with fallback"""
        prompt = f"""Analyze this prescription for a {patient_age}-year-old patient:

Prescription: {prescription_text}

Check if dosages are appropriate for this age group. Provide analysis:"""
        
        analysis = self.query_granite_model(prompt)
        
        # Use fallback if AI fails
        if any(error in analysis for error in ["Error", "❌", "API Error", "failed"]):
            print("🔄 Using fallback dosage analysis")
            return self.analyze_dosage_fallback(prescription_text, patient_age)
        
        age_group = 'pediatric' if patient_age < 18 else 'adult' if patient_age < 65 else 'geriatric'
        
        return {
            'analysis': analysis,
            'age_group': age_group,
            'recommendations': 'AI-generated dosage analysis completed' if analysis else 'Review dosage carefully'
        }
    
    def get_drug_alternatives(self, drug: str) -> List[str]:
        """Get alternative drugs with enhanced fallback"""
        prompt = f"""List 3-5 alternative medications to {drug}. Provide only drug names separated by commas:

Alternatives to {drug}:"""
        
        result = self.query_granite_model(prompt)
        
        if result and not any(error in result for error in ["Error", "❌", "API Error"]):
            try:
                alternatives = [alt.strip() for alt in result.split(',')]
                alternatives = [alt for alt in alternatives if len(alt) > 2][:5]
                if alternatives:
                    return alternatives
            except:
                pass
        
        # Enhanced fallback alternatives
        common_alternatives = {
            'aspirin': ['ibuprofen', 'acetaminophen', 'naproxen', 'celecoxib'],
            'ibuprofen': ['aspirin', 'naproxen', 'acetaminophen', 'diclofenac'],
            'metformin': ['glyburide', 'glipizide', 'insulin', 'sitagliptin'],
            'lisinopril': ['losartan', 'enalapril', 'captopril', 'valsartan'],
            'simvastatin': ['atorvastatin', 'rosuvastatin', 'pravastatin', 'lovastatin'],
            'warfarin': ['rivaroxaban', 'apixaban', 'dabigatran', 'enoxaparin'],
            'omeprazole': ['lansoprazole', 'esomeprazole', 'pantoprazole', 'rabeprazole']
        }
        
        return common_alternatives.get(drug.lower(), [f'Consult physician for {drug} alternatives'])