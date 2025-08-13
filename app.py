import streamlit as st
import requests
import json

# Page config
st.set_page_config(
    page_title="AI Medical Prescription Verifier",
    page_icon="💊",
    layout="wide"
)

# API Base URL
API_BASE_URL = "http://localhost:8000"

def main():
    st.title("🏥 AI Medical Prescription Verification System")
    st.markdown("*Powered by IBM Granite Model*")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a feature:",
        ["Home", "Drug Interaction Checker", "Dosage Verification & Alternatives"]
    )
    
    if page == "Home":
        show_home_page()
    elif page == "Drug Interaction Checker":
        show_interaction_checker()
    elif page == "Dosage Verification & Alternatives":
        show_dosage_checker()

def show_home_page():
    st.header("Welcome to the AI Medical Prescription Verification System")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔍 Drug Interaction Checker")
        st.write("""
        - Input prescription text
        - Automatically extract drug names
        - Check for dangerous drug interactions
        - Get severity ratings and descriptions
        """)
        
    with col2:
        st.subheader("💊 Dosage Verification")
        st.write("""
        - Verify appropriate dosages based on age
        - Get alternative medication suggestions
        - Age-specific recommendations
        - Safety guidelines
        """)
    
    st.info("⚠️ **Disclaimer**: This system is for educational purposes only. Always consult healthcare professionals for medical decisions.")

def show_interaction_checker():
    st.header("🔍 Drug Interaction Checker")
    
    # Input form
    with st.form("interaction_form"):
        prescription_text = st.text_area(
            "Enter Prescription Text:",
            placeholder="E.g., Patient prescribed aspirin 100mg daily and warfarin 5mg daily for cardiovascular protection...",
            height=150
        )
        
        submitted = st.form_submit_button("Check Interactions")
        
        if submitted and prescription_text:
            with st.spinner("Analyzing prescription for drug interactions..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/check_interactions",
                        json={"prescription_text": prescription_text},
                        headers={"Content-Type": "application/json"}
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Display results
                        st.success(f"✅ Analysis Complete! Found {len(data['drugs_found'])} drugs")
                        
                        # Drugs found
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            st.subheader("Drugs Detected:")
                            for drug in data['drugs_found']:
                                st.write(f"• {drug.title()}")
                        
                        with col2:
                            st.subheader("Drug Interactions:")
                            if data['interactions']:
                                for interaction in data['interactions']:
                                    severity_color = {
                                        'HIGH': '🔴',
                                        'MEDIUM': '🟡',
                                        'LOW': '🟢'
                                    }
                                    
                                    st.warning(f"""
                                    **{severity_color.get(interaction['severity'], '⚪')} {interaction['severity']} Severity**
                                    
                                    **Drugs**: {interaction['drug1'].title()} + {interaction['drug2'].title()}
                                    
                                    **Interaction**: {interaction['description']}
                                    """)
                            else:
                                st.info("✅ No known drug interactions found!")
                    
                    else:
                        st.error(f"Error: {response.status_code} - {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API. Make sure the FastAPI backend is running on port 8000.")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

def show_dosage_checker():
    st.header("💊 Dosage Verification & Alternatives")
    
    # Input form
    with st.form("dosage_form"):
        col1, col2 = st.columns([3, 1])
        
        with col1:
            prescription_text = st.text_area(
                "Enter Prescription Text:",
                placeholder="E.g., Metformin 500mg twice daily, Lisinopril 10mg once daily...",
                height=150
            )
        
        with col2:
            patient_age = st.number_input("Patient Age:", min_value=1, max_value=120, value=45)
        
        submitted = st.form_submit_button("Analyze Dosage")
        
        if submitted and prescription_text:
            with st.spinner("Analyzing dosage and finding alternatives..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/check_dosage",
                        json={
                            "prescription_text": prescription_text,
                            "patient_age": patient_age
                        },
                        headers={"Content-Type": "application/json"}
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        st.success("✅ Dosage Analysis Complete!")
                        
                        # Display results in tabs
                        tab1, tab2, tab3 = st.tabs(["📊 Dosage Analysis", "💊 Detected Drugs", "🔄 Alternatives"])
                        
                        with tab1:
                            st.subheader(f"Analysis for {data['dosage_analysis']['age_group'].title()} Patient (Age: {patient_age})")
                            st.info(data['dosage_analysis']['analysis'])
                            st.write(f"**Recommendation**: {data['dosage_analysis']['recommendations']}")
                        
                        with tab2:
                            st.subheader("Drugs Found in Prescription:")
                            for drug in data['drugs_found']:
                                st.write(f"• {drug.title()}")
                        
                        with tab3:
                            st.subheader("Alternative Medications:")
                            for drug, alternatives in data['alternatives'].items():
                                with st.expander(f"Alternatives to {drug.title()}"):
                                    for alt in alternatives:
                                        st.write(f"• {alt}")
                    
                    else:
                        st.error(f"Error: {response.status_code} - {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API. Make sure the FastAPI backend is running on port 8000.")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()