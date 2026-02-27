import streamlit as st
import requests
import json
from streamlit_lottie import st_lottie
from frontend.components import display_results, inject_floating_chat

# Set page config
st.set_page_config(
    page_title="College Admission Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "user_name" not in st.session_state:
    st.session_state.user_name = "Student"

@st.dialog("Welcome to College Admission Assistant!")
def ask_for_name():
    st.write("Please enter your name to personalize your experience.")
    name = st.text_input("Name", placeholder="e.g., John Doe")
    if st.button("Start Exploring", type="primary"):
        if name.strip():
            st.session_state.user_name = name.strip()
        st.session_state.welcome_shown = True
        st.rerun()

if "welcome_shown" not in st.session_state:
    ask_for_name()



# Load custom CSS to override Steamlit defaults and match `acmklh` typography
st.markdown("""
    <style>
    @import url('https://api.fontshare.com/v2/css?f[]=clash-display@400,500,600,700&f[]=satoshi@400,500,700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Satoshi', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Clash Display', sans-serif !important;
        font-weight: 600 !important;
        color: #0f172a !important;
    }
    
    /* Sliding Background Marquee */
    .marquee-container {
        width: 100%;
        overflow: hidden;
        background: #0f172a;
        color: white;
        padding: 10px 0;
        border-radius: 8px;
        margin-top: 40px;
    }
    .marquee-content {
        display: inline-block;
        white-space: nowrap;
        animation: marquee 25s linear infinite;
        font-weight: 500;
        letter-spacing: 1px;
    }
    @keyframes marquee {
        0% { transform: translateX(100vw); }
        100% { transform: translateX(-100%); }
    }
    </style>
""", unsafe_allow_html=True)



# Load Lottie Animation (External API)
@st.cache_data
def load_lottieurl(url: str):
    try:
        r = requests.get(url)
        return r.json() if r.status_code == 200 else None
    except:
        return None

# Top Section Setup
col_text, col_anim = st.columns([3, 1])
with col_text:
    st.title("🎓 College Admission Assistant")
    st.markdown("### Find your **Dream**, **Target**, and **Safe** colleges based on your profile.")
    st.markdown("Leverage our AI-powered engine via **FastAPI** to cut through the noise and get a personalized path to your future.")
    
with col_anim:
    lottie_url = "https://lottie.host/8b72c7a1-37cd-4f51-a9c6-2c502da2ea06/XzL9kLMB1P.json"
    lottie_json = load_lottieurl(lottie_url)
    if lottie_json:
        st_lottie(lottie_json, height=180, key="graduation_anim")

# API Configuration
FASTAPI_URL = "http://localhost:8000/api/recommendations"

# Sidebar for Input
with st.sidebar:
    user_name = st.session_state.user_name
    header_text = f"👤 Hi {user_name}!"
    st.markdown(f'<h2 style="text-align:center;">{header_text}</h2>', unsafe_allow_html=True)
    AVAILABLE_EXAMS = [
        "JEE MAIN", "MHT-CET", "KCET", "COMEDK", "TNEA", "TS EAMCET", "AP EAPCET", 
        "WBJEE", "GUJCET", "OJEE", "KEAM", "UPCET", "JAC Delhi", "PTU", "HSTES", 
        "REAP", "MP DTE", "JCECE", "CG PET", "Assam CEE", "UKSEE"
    ]
    
    st.markdown("### 📝 Exam Results")
    selected_exams = st.multiselect("Select Exams Written", AVAILABLE_EXAMS, default=["JEE MAIN"])
    
    exam_ranks = {}
    for exam in selected_exams:
        exam_ranks[exam] = st.number_input(f"📈 {exam} Rank", min_value=1, max_value=2000000, value=50000, step=100)
        
    st.markdown("---")
    user_budget = st.number_input("💰 Annual Budget (₹)", min_value=0, value=2000000, step=10000)
    
    INDIAN_STATES = [
        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", 
        "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", 
        "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", 
        "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", 
        "Uttarakhand", "West Bengal", "Delhi", "Jammu and Kashmir", "Puducherry"
    ]
    user_state = st.selectbox("🗺️ Preferred State", INDIAN_STATES, index=INDIAN_STATES.index("Tamil Nadu") if "Tamil Nadu" in INDIAN_STATES else 0)
    categories = [
        "General / Open", 
        "General-EWS", 
        "OBC-NCL (Central List)", 
        "OBC (State List)", 
        "SC", 
        "ST", 
        "VJ / NT", 
        "SBC", 
        "PWD / Disabled"
    ]
    user_category = st.selectbox("📋 Category", categories)

                
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        find_button = st.button("🚀 Find My Colleges", use_container_width=True, type="primary")
    with col_btn2:
        save_profile_btn = st.button("💾 Save Profile", use_container_width=True)

# Main Application Logic
if save_profile_btn:
    if "user" not in st.session_state:
        st.sidebar.error("Please login to save your profile.")
    else:
        profile_payload = {
            "name": user_name,
            "exam_ranks": exam_ranks,
            "budget": user_budget,
            "state": user_state,
            "category": user_category
        }
        with st.spinner("Saving to MongoDB..."):
            try:
                res = requests.post("http://localhost:8000/api/auth/save_profile", json={
                    "email": st.session_state["user"],
                    "profile_data": profile_payload
                })
                if res.status_code == 200:
                    st.sidebar.success("✅ Profile saved!")
                else:
                    st.sidebar.error("Failed to save profile.")
            except:
                st.sidebar.error("Database connection error.")

if find_button:
    with st.spinner("🧠 Sending profile to FastAPI Backend for generation..."):
        
        profile_payload = {
            "name": user_name,
            "exam_ranks": exam_ranks,
            "budget": user_budget,
            "state": user_state,
            "category": user_category
        }
        
        try:
            # Connect to our new Backend Tier
            response = requests.post(FASTAPI_URL, json=profile_payload)
            if response.status_code == 200:
                final_json_data = response.json()
                display_results(final_json_data)
                
                # Auto-scroll the page down smoothly when results populate
                st.markdown(
                    """
                    <script>
                        const doc = window.parent.document;
                        doc.documentElement.scrollTo({
                            top: doc.body.scrollHeight / 1.5,
                            behavior: 'smooth'
                        });
                    </script>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.error(f"Backend API Error: {response.status_code}")
        except requests.exceptions.ConnectionError:
            st.error("🚨 Could not connect to the Backend API. Make sure the FastAPI server is running with `python -m uvicorn backend.main:app`")

else:
    st.info("👈 Enter your details in the sidebar and click **Find My Colleges** to query the backend.")
    
    # Placeholder Info Grid
    c1, c2, c3 = st.columns(3)
    c1.markdown("### 📊 Data-Driven\nAnalyzes past admission cutoffs using our robust filtering system via APIs.")
    c2.markdown("### 🔍 Context-Aware\nOur Python RAG pipeline pulls specific nuances, placement stats, and hidden gems.")
    c3.markdown("### 🤖 Multi-Agent LLM\nWe synthesize everything into an actionable JSON shortlist securely from our backend.")

# Universal UI Component
st.markdown("""
    <div class="marquee-container">
        <div class="marquee-content">
            🚀 Join 10,000+ students who found their dream college • 🎯 98% prediction accuracy for state engineering counseling • 💡 FastAPI + Streamlit Hybrid Architecture • 🤖 Real-time AI processing
        </div>
    </div>
""", unsafe_allow_html=True)


