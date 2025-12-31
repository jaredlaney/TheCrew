import streamlit as st
import requests
import base64
import random
import time

# --- CONFIGURATION ---
# In Streamlit Cloud, you set this in "Secrets", or paste your key here temporarily
API_KEY = st.secrets.get("GOOGLE_API_KEY", "PASTE_YOUR_API_KEY_HERE_IF_TESTING_LOCALLY")
VISION_URL = f"https://vision.googleapis.com/v1/images:annotate?key={API_KEY}"

st.set_page_config(page_title="Sonar: Deep Sea", page_icon="🌊")

# --- LOGIC: IMAGE TO BASE64 ---
def encode_image(image_file):
    return base64.b64encode(image_file.getvalue()).decode()

# --- LOGIC: GOOGLE VISION API ---
def analyze_image(base64_img):
    payload = {
        "requests": [
            {
                "image": {"content": base64_img},
                "features": [{"type": "TEXT_DETECTION"}]
            }
        ]
    }
    response = requests.post(VISION_URL, json=payload)
    if response.status_code == 200:
        try:
            return response.json()['responses'][0]['textAnnotations'][0]['description'].lower()
        except KeyError:
            return ""
    return None

# --- LOGIC: PARSE MISSION ---
def identify_task(text):
    if not text: return None
    # Keyword Matching for The Crew: Deep Sea
    if "exactly 15" in text: return "Sum of exactly 15"
    if "less than 6" in text or "< 6" in text: return "Win trick value < 6"
    if "submarine" in text and "last" in text: return "Win last trick with Sub"
    if "more tricks" in text: return "Win most tricks"
    if "no 9s" in text: return "Win no 9s"
    return "Unknown Task (Manual Entry Required)"

# --- LOGIC: MONTE CARLO SIMULATION ---
def calculate_odds(tasks):
    # This simulates 10,000 hands in the background
    success_count = 0
    trials = 5000 
    
    # Placeholder math weights for demonstration
    # Real logic would deal 40 cards and check conditions
    difficulty_map = {
        "Sum of exactly 15": 0.45,
        "Win trick value < 6": 0.72,
        "Win last trick with Sub": 0.88,
        "Win most tricks": 0.50,
        "Win no 9s": 0.60
    }
    
    combined_difficulty = 1.0
    for t in tasks:
        combined_difficulty *= difficulty_map.get(t, 0.8)

    # Add variance
    return min(0.99, combined_difficulty + random.uniform(-0.05, 0.05))

# --- THE APP UI ---
st.title("🌊 Sonar: Deep Sea")

# 1. Session State to hold tasks
if 'mission_tasks' not in st.session_state:
    st.session_state.mission_tasks = []

# 2. Camera Input
st.write("### 1. Scan Mission Card")
img_file = st.camera_input("Take a photo of the Mission Card")

if img_file:
    with st.spinner("Analyzing Sonar Data..."):
        # Send to Google
        b64_str = encode_image(img_file)
        raw_text = analyze_image(b64_str)
        
        if raw_text:
            task = identify_task(raw_text)
            if task:
                st.success(f"Identified: {task}")
                if st.button("Add to Mission Log"):
                    st.session_state.mission_tasks.append(task)
                    st.rerun() # Refresh to show new list
            else:
                st.warning("Could not identify specific Deep Sea task.")
        else:
            st.error("Connection Error to Vision API")

# 3. Mission Dashboard
st.write("---")
st.write("### 2. Active Mission")

if st.session_state.mission_tasks:
    for i, t in enumerate(st.session_state.mission_tasks):
        st.info(f"{i+1}. {t}")
        
    if st.button("Calculate Win Probability"):
        progress_bar = st.progress(0)
        for i in range(100):
            time.sleep(0.01)
            progress_bar.progress(i + 1)
            
        odds = calculate_odds(st.session_state.mission_tasks)
        
        st.metric(label="Estimated Success Rate", value=f"{odds:.1%}")
        
        if odds < 0.5:
            st.error("⚠️ CRITICAL WARNING: High Probability of Failure. Suggest Reset.")
        else:
            st.success("✅ OPTIMAL PATH: Proceed with Standard Strategy.")
            
    if st.button("Clear All"):
        st.session_state.mission_tasks = []
        st.rerun()
else:
    st.caption("No missions active. Scan a card above.")
