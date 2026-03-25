import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from PIL import Image

# ---------------- LOAD ENV ---------------- #
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("API Key not found. Please add it in .env file")
    st.stop()

# Configure the API
genai.configure(api_key=API_KEY)

# FIXED MODEL FOR 2026: Using Gemini 3 Flash
# 'gemini-1.5-flash-latest' is no longer supported.
model = genai.GenerativeModel('gemini-3-flash-preview')

# ---------------- UI ---------------- #
st.set_page_config(page_title="AgroSathi - AI Agent", layout="wide")

st.title("🌱 AgroSathi - AI Agent for Farmers")

# ---------------- SIDEBAR ---------------- #
st.sidebar.title("Your Farm Details")

states = [
    "Andhra Pradesh","Telangana","Tamil Nadu","Karnataka","Kerala",
    "Maharashtra","Gujarat","Punjab","Haryana","Rajasthan",
    "Uttar Pradesh","Madhya Pradesh","West Bengal","Bihar","Odisha"
]

crops = [
    "Rice","Wheat","Maize","Cotton","Sugarcane","Tomato",
    "Onion","Potato","Chilli","Groundnut","Soybean","Mustard"
]

district = st.sidebar.selectbox("State", states)
crop = st.sidebar.selectbox("Crop", crops)
lang = st.sidebar.selectbox("Language", ["English", "Telugu", "Hindi"])

# ✅ Language control
if lang == "Telugu":
    lang_instruction = "Telugu (తెలుగు)"
elif lang == "Hindi":
    lang_instruction = "Hindi (हिंदी)"
else:
    lang_instruction = "English"

# ---------------- TABS ---------------- #
tab1, tab2, tab3 = st.tabs([
    "🔍 Disease Detection",
    "📈 Market Prices",
    "🏛️ Government Schemes"
])

# ---------------- TAB 1 ---------------- #
with tab1:
    st.subheader("Describe your crop problem")
    col1, col2 = st.columns(2)

    with col1:
        problem = st.text_area("What do you see on your crop?")
        uploaded = st.file_uploader("Upload crop image", type=["jpg", "jpeg", "png"])

        if st.button("Diagnose crop"):
            if not problem:
                st.warning("Please describe the problem")
            else:
                with st.spinner("Analyzing with Gemini 3..."):
                    prompt = f"""
                    You are an agricultural expert.
                    Crop: {crop}
                    Location: {district}
                    Problem: {problem}

                    IMPORTANT:
                    Respond ONLY in {lang_instruction}.
                    Provide clear solution and prevention tips.
                    """
                    
                    try:
                        # If image is uploaded, send both text and image
                        if uploaded:
                            img = Image.open(uploaded)
                            response = model.generate_content([prompt, img])
                        else:
                            response = model.generate_content(prompt)
                            
                        st.success("Diagnosis Result")
                        st.write(response.text)
                    except Exception as e:
                        st.error("API Error: The model might be busy or the key is invalid.")
                        st.write(e)

    with col2:
        if uploaded:
            st.image(uploaded, caption="Uploaded Image", use_container_width=True)

# ---------------- TAB 2 ---------------- #
with tab2:
    st.subheader(f"Market prices for {crop}")

    price_data = {
        "Rice": "2100 - 2400", "Wheat": "2000 - 2500", "Cotton": "6000 - 8000",
        "Tomato": "800 - 1400", "Chilli": "8500 - 11000", "Maize": "1800 - 2200"
    }

    col1, col2, col3 = st.columns(3)
    col1.metric("Today's price (per quintal)", price_data.get(crop, "N/A"))
    col2.metric("Trend vs last week", "3.2%", delta="Up")
    col3.metric("Best nearby mandi", district)

    if st.button("Get detailed market advice"):
        with st.spinner("Fetching market insights..."):
            prompt = f"Market expert advice for {crop} in {district}. Language: {lang_instruction}. 1. Trend 2. Best place to sell 3. Timing 4. Tips."
            try:
                response = model.generate_content(prompt)
                st.info(response.text)
            except Exception as e:
                st.error("API Error")
                st.write(e)

# ---------------- TAB 3 ---------------- #
with tab3:
    st.subheader("Government Scheme Eligibility Checker")
    land = st.number_input("Acres of land", min_value=0.1, max_value=100.0, value=2.0)
    income = st.selectbox("Annual household income", ["Below 1 lakh", "1-2 lakh", "2-5 lakh", "Above 5 lakh"])

    if st.button("Check eligibility"):
        with st.spinner("Checking schemes..."):
            prompt = f"Farmer in {district} growing {crop} with {land} acres and {income} income. List eligible schemes (PM Kisan, etc.) in {lang_instruction}."
            try:
                response = model.generate_content(prompt)
                st.success("Eligible Schemes")
                st.write(response.text)
            except Exception as e:
                st.error("API Error")
                st.write(e)

st.divider()
st.caption("AgroSathi AI Project © 2026")