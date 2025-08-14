import streamlit as st
import requests
import json
import pandas as pd
from datetime import datetime

# Page config
st.set_page_config(
    page_title="AI Medical Prescription Verifier",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #000000;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    .danger-alert {
        background: #ff0000;
        border-left: 4px solid #f44336;
        padding: 1rem;
        border-radius: 4px;
    }
    .warning-alert {
        background: #ffaa00;
        border-left: 4px solid #ff9800;
        padding: 1rem;
        border-radius: 4px;
    }
    .success-alert {
        background: #00ff00;
        border-left: 4px solid #4caf50;
        padding: 1rem;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

# API Base URL
API_BASE_URL = "http://localhost:8000"

def check_api_connection():
    """Check if FastAPI backend is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        return response.status_code == 200
    except:
        return False

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🏥 AI Medical Prescription Verification System</h1>
        <p><i>Powered by Team Illusion🔥</i></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check API connection
    if not check_api_connection():
        st.error("⚠️ **Backend API is not running!** Please start the FastAPI server first.")
        st.code("python api_backend.py", language="bash")
        return
    
    # Sidebar for navigation
    st.sidebar.title("🧭 Navigation")
    st.sidebar.markdown("---")
    
    page = st.sidebar.selectbox(
        "Choose a feature:",
        ["🏠 Home", "🔍 Drug Interaction Checker", "💊 Dosage Verification", "📊 Statistics", "ℹ️ About"]
    )
    
    # Page routing
    if page == "🏠 Home":
        show_home_page()
    elif page == "🔍 Drug Interaction Checker":
        show_interaction_checker()
    elif page == "💊 Dosage Verification":
        show_dosage_checker()
    elif page == "📊 Statistics":
        show_statistics_page()
    elif page == "ℹ️ About":
        show_about_page()

def show_home_page():
    st.header("🏠 Welcome to the AI Medical Prescription Verification System")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>🔍 Drug Interaction Checker</h3>
            <ul>
                <li>AI-powered drug name extraction</li>
                <li>Comprehensive interaction database</li>
                <li>Severity-based risk assessment</li>
                <li>Real-time analysis</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>💊 Dosage Verification</h3>
            <ul>
                <li>Age-specific dosing guidelines</li>
                <li>Alternative medication suggestions</li>
                <li>Pediatric/Adult/Geriatric considerations</li>
                <li>Safety recommendations</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>📊 Advanced Features</h3>
            <ul>
                <li>Herbal supplement interactions</li>
                <li>Statistical analysis</li>
                <li>Drug alternative database</li>
                <li>Clinical decision support</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Drug Interactions", "48+", "🔴")
    with col2:
        st.metric("Supported Drugs", "50+", "💊")
    with col3:
        st.metric("Severity Levels", "3", "⚠️")
    with col4:
        st.metric("Success Rate", "95%", "✅")
    
    st.info("⚠️ **Medical Disclaimer**: This system is for educational and research purposes only. Always consult healthcare professionals for medical decisions.")

def show_interaction_checker():
    st.header("🔍 Drug Interaction Checker")
    
    # Sample inputs for quick testing
    st.sidebar.markdown("### 🚀 Quick Test Cases")
    sample_inputs = {
        "High Risk Cardiac": "Patient prescribed warfarin 5mg daily and aspirin 81mg daily for cardiovascular protection",
        "Diabetes + Pain": "Metformin 1000mg twice daily and tramadol 50mg for pain, patient also takes sertraline",
        "Herbal Interactions": "Patient taking warfarin also uses St. John's wort supplement and ginkgo biloba",
        "Simple Case": "Acetaminophen 500mg every 6 hours and multivitamin daily"
    }
    
    selected_sample = st.sidebar.selectbox("Select a test case:", ["Custom Input"] + list(sample_inputs.keys()))
    
    # Input form
    with st.form("interaction_form"):
        if selected_sample != "Custom Input":
            prescription_text = st.text_area(
                "Enter Prescription Text:",
                value=sample_inputs[selected_sample],
                height=150,
                help="AI will extract drug names from this text"
            )
        else:
            prescription_text = st.text_area(
                "Enter Prescription Text:",
                placeholder="E.g., Patient prescribed aspirin 100mg daily and warfarin 5mg daily for cardiovascular protection...",
                height=150,
                help="AI will extract drug names from this text"
            )
        
        submitted = st.form_submit_button("🔍 Check Interactions", use_container_width=True)
        
        if submitted and prescription_text:
            with st.spinner("🤖 AI is analyzing prescription for drug interactions..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/check_interactions",
                        json={"prescription_text": prescription_text},
                        headers={"Content-Type": "application/json"},
                        timeout=60
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Display results
                        st.success(f"✅ Analysis Complete! Found {len(data['drugs_found'])} drugs")
                        
                        # Create two columns for results
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            st.subheader("💊 Drugs Detected")
                            if data['drugs_found']:
                                for i, drug in enumerate(data['drugs_found'], 1):
                                    st.write(f"{i}. **{drug.title()}**")
                            else:
                                st.warning("No drugs detected")
                        
                        with col2:
                            st.subheader("⚠️ Drug Interactions")
                            if data['interactions']:
                                for interaction in data['interactions']:
                                    severity_config = {
                                        'HIGH': {'color': '🔴', 'class': 'danger-alert'},
                                        'MEDIUM': {'color': '🟡', 'class': 'warning-alert'},
                                        'LOW': {'color': '🟢', 'class': 'success-alert'}
                                    }
                                    
                                    config = severity_config.get(interaction['severity'], {'color': '⚪', 'class': 'metric-card'})
                                    
                                    st.markdown(f"""
                                    <div class="{config['class']}">
                                        <h4>{config['color']} {interaction['severity']} SEVERITY</h4>
                                        <p><strong>Interaction:</strong> {interaction['drug1'].title()} + {interaction['drug2'].title()}</p>
                                        <p><strong>Description:</strong> {interaction['description']}</p>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    st.markdown("<br>", unsafe_allow_html=True)
                            else:
                                st.markdown("""
                                <div class="success-alert">
                                    <h4>✅ No Known Drug Interactions Found!</h4>
                                    <p>The analyzed medications do not have known dangerous interactions in our database.</p>
                                </div>
                                """, unsafe_allow_html=True)
                        
                        # Summary statistics
                        if data['interactions']:
                            st.markdown("---")
                            st.subheader("📊 Interaction Summary")
                            
                            severity_counts = {}
                            for interaction in data['interactions']:
                                severity = interaction['severity']
                                severity_counts[severity] = severity_counts.get(severity, 0) + 1
                            
                            cols = st.columns(len(severity_counts))
                            for i, (severity, count) in enumerate(severity_counts.items()):
                                color = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢'}.get(severity, '⚪')
                                with cols[i]:
                                    st.metric(f"{color} {severity}", count)
                    
                    else:
                        st.error(f"❌ API Error: {response.status_code}")
                        st.code(response.text)
                        
                except requests.exceptions.Timeout:
                    st.error("⏰ Request timed out. The AI model might be loading. Please try again.")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API. Make sure the FastAPI backend is running on port 8000.")
                except Exception as e:
                    st.error(f"❌ Unexpected error: {str(e)}")

def show_dosage_checker():
    st.header("💊 Dosage Verification & Alternatives")
    
    # Quick test cases
    st.sidebar.markdown("### 🚀 Quick Test Cases")
    dosage_samples = {
        "Pediatric (8 years)": {"text": "Amoxicillin 250mg three times daily, Acetaminophen 160mg every 4 hours", "age": 8},
        "Adult (45 years)": {"text": "Metformin 850mg twice daily, Lisinopril 20mg once daily, Atorvastatin 40mg at bedtime", "age": 45},
        "Elderly (78 years)": {"text": "Digoxin 0.125mg daily, Furosemide 20mg daily, Warfarin 2mg daily", "age": 78},
        "High Dose": {"text": "Ibuprofen 800mg four times daily, Tramadol 100mg every 6 hours", "age": 35}
    }
    
    selected_dosage_sample = st.sidebar.selectbox("Select a test case:", ["Custom Input"] + list(dosage_samples.keys()))
    
    # Input form
    with st.form("dosage_form"):
        col1, col2 = st.columns([3, 1])
        
        with col1:
            if selected_dosage_sample != "Custom Input":
                prescription_text = st.text_area(
                    "Enter Prescription Text:",
                    value=dosage_samples[selected_dosage_sample]["text"],
                    height=150
                )
            else:
                prescription_text = st.text_area(
                    "Enter Prescription Text:",
                    placeholder="E.g., Metformin 500mg twice daily, Lisinopril 10mg once daily...",
                    height=150
                )
        
        with col2:
            if selected_dosage_sample != "Custom Input":
                patient_age = st.number_input("Patient Age:", min_value=1, max_value=120, 
                                            value=dosage_samples[selected_dosage_sample]["age"])
            else:
                patient_age = st.number_input("Patient Age:", min_value=1, max_value=120, value=45)
            
            age_group = "👶 Pediatric" if patient_age < 18 else "👨 Adult" if patient_age < 65 else "👴 Geriatric"
            st.info(f"Age Group: {age_group}")
        
        submitted = st.form_submit_button("💊 Analyze Dosage", use_container_width=True)
        
        if submitted and prescription_text:
            with st.spinner("🤖 AI is analyzing dosage and finding alternatives..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/check_dosage",
                        json={
                            "prescription_text": prescription_text,
                            "patient_age": patient_age
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=60
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        st.success("✅ Dosage Analysis Complete!")
                        
                        # Display results in tabs
                        tab1, tab2, tab3, tab4 = st.tabs(["📊 Dosage Analysis", "💊 Detected Drugs", "🔄 Alternatives", "📋 Summary"])
                        
                        with tab1:
                            st.subheader(f"Analysis for {data['dosage_analysis']['age_group'].title()} Patient (Age: {patient_age})")
                            
                            # Display analysis with proper formatting
                            analysis_text = data['dosage_analysis']['analysis']
                            st.markdown(f"""
                            <div class="metric-card">
                                <h4>🔍 Detailed Analysis</h4>
                                <p>{analysis_text}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.markdown(f"**💡 Recommendation**: {data['dosage_analysis']['recommendations']}")
                        
                        with tab2:
                            st.subheader("💊 Drugs Found in Prescription")
                            if data['drugs_found']:
                                for i, drug in enumerate(data['drugs_found'], 1):
                                    st.write(f"{i}. **{drug.title()}**")
                            else:
                                st.warning("No drugs detected in the prescription text")
                        
                        with tab3:
                            st.subheader("🔄 Alternative Medications")
                            for drug, alternatives in data['alternatives'].items():
                                with st.expander(f"Alternatives to **{drug.title()}**", expanded=True):
                                    if alternatives and alternatives != ['No alternatives found']:
                                        for j, alt in enumerate(alternatives, 1):
                                            st.write(f"{j}. {alt.title()}")
                                    else:
                                        st.info("No alternatives available in database")
                        
                        with tab4:
                            st.subheader("📋 Analysis Summary")
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Drugs Analyzed", len(data['drugs_found']))
                            with col2:
                                st.metric("Age Group", data['dosage_analysis']['age_group'].title())
                            with col3:
                                st.metric("Alternatives Found", sum(len(alts) for alts in data['alternatives'].values()))
                            
                            st.markdown("---")
                            st.info("💡 **Tip**: Always verify dosages with current medical literature and consider patient-specific factors.")
                    
                    else:
                        st.error(f"❌ API Error: {response.status_code}")
                        st.code(response.text)
                        
                except requests.exceptions.Timeout:
                    st.error("⏰ Request timed out. The AI model might be loading. Please try again.")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API. Make sure the FastAPI backend is running on port 8000.")
                except Exception as e:
                    st.error(f"❌ Unexpected error: {str(e)}")

def show_statistics_page():
    st.header("📊 System Statistics & Database Insights")
    
    # Load interaction data for statistics
    try:
        df = pd.read_csv('data/sample_interactions.csv')
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔢 Database Statistics")
            
            # Basic stats
            total_interactions = len(df)
            unique_drugs = len(set(df['drug1'].tolist() + df['drug2'].tolist()))
            
            st.metric("Total Interactions", total_interactions)
            st.metric("Unique Drugs", unique_drugs)
            
            # Severity distribution
            severity_counts = df['severity'].value_counts()
            st.subheader("⚠️ Severity Distribution")
            
            for severity, count in severity_counts.items():
                color = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢'}.get(severity, '⚪')
                percentage = (count / total_interactions) * 100
                st.write(f"{color} **{severity}**: {count} interactions ({percentage:.1f}%)")
            
            # Create a bar chart
            st.bar_chart(severity_counts)
        
        with col2:
            st.subheader("🏥 Most Common Drug Categories")
            
            # Analyze most common drugs
            all_drugs = df['drug1'].tolist() + df['drug2'].tolist()
            drug_counts = pd.Series(all_drugs).value_counts().head(10)
            
            st.write("**Top 10 Most Interactive Drugs:**")
            for i, (drug, count) in enumerate(drug_counts.items(), 1):
                st.write(f"{i}. **{drug.title()}**: {count} interactions")
            
            # Most dangerous combinations
            st.subheader("⚠️ High-Risk Combinations")
            high_risk = df[df['severity'] == 'HIGH'].head(5)
            
            for _, row in high_risk.iterrows():
                st.error(f"🔴 **{row['drug1'].title()}** + **{row['drug2'].title()}**")
                st.caption(row['interaction_description'])
        
        # Interaction network visualization (simplified)
        st.markdown("---")
        st.subheader("🕸️ Interaction Network Overview")
        
        # Create a simple interaction matrix
        interaction_matrix = []
        drugs_list = list(set(df['drug1'].tolist() + df['drug2'].tolist()))[:10]  # Top 10 for visualization
        
        for drug1 in drugs_list:
            row = []
            for drug2 in drugs_list:
                if drug1 == drug2:
                    row.append(0)
                else:
                    interaction_exists = len(df[
                        ((df['drug1'] == drug1) & (df['drug2'] == drug2)) |
                        ((df['drug1'] == drug2) & (df['drug2'] == drug1))
                    ]) > 0
                    row.append(1 if interaction_exists else 0)
            interaction_matrix.append(row)
        
        # Display as a heatmap-like table
        matrix_df = pd.DataFrame(interaction_matrix, index=drugs_list, columns=drugs_list)
        st.dataframe(matrix_df, use_container_width=True)
        
    except FileNotFoundError:
        st.error("📁 Database file not found. Please ensure 'data/sample_interactions.csv' exists.")
    except Exception as e:
        st.error(f"❌ Error loading statistics: {str(e)}")

def show_about_page():
    st.header("ℹ️ About This System")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Project Overview")
        st.write("""
        This AI Medical Prescription Verification System is designed to assist healthcare 
        professionals and researchers in identifying potential drug interactions and 
        verifying appropriate dosages.
        
        **Key Features:**
        - AI-powered drug name extraction using IBM Granite model
        - Comprehensive drug interaction database
        - Age-specific dosage recommendations
        - Alternative medication suggestions
        - Herbal supplement interaction checking
        """)
        
        st.subheader("🔧 Technical Stack")
        st.code("""
        Frontend: Streamlit
        Backend: FastAPI
        AI Model: IBM Granite 3.0-2B-Instruct
        Database: CSV-based interaction data
        APIs: Hugging Face Inference API
        """)
    
    with col2:
        st.subheader("⚠️ Important Disclaimers")
        st.warning("""
        **Medical Disclaimer:**
        
        This system is for educational and research purposes only. 
        It should NOT be used as a substitute for professional medical advice, 
        diagnosis, or treatment.
        
        **Always:**
        - Consult healthcare professionals
        - Verify dosages with current medical literature
        - Consider patient-specific factors
        - Use clinical judgment
        """)
        
        st.subheader("👥 Development Team")
        st.info("""
        **Team Illusion**
        
        Developed as part of AI/ML research project focusing on 
        healthcare applications and drug safety.
        
        **Contact**: For questions or contributions, please reach out 
        through the project repository.
        """)
        
        st.subheader("🔄 Version History")
        st.write("""
        - **v1.0**: Initial release with basic interaction checking
        - **v1.1**: Added dosage verification
        - **v1.2**: Enhanced UI and error handling
        - **v1.3**: Added statistics and alternative suggestions
        """)

if __name__ == "__main__":
    main()