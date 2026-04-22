import streamlit as st
import pandas as pd
import sqlite3
import os
import subprocess
import time
from datetime import date
from config import DB_PATH

# ─────────────────────────────────────────────
# ADVANCED UI & FULL SCREEN DARK MODE
# ─────────────────────────────────────────────
st.set_page_config(page_title="AI Attendance Pro", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
    /* 1. Hide Streamlit Header (White line at top) & Footer */
    header {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stAppDeployButton {display:none;}

    /* 2. Full Screen Background with no gaps */
    .stApp {
        background: radial-gradient(circle at top right, #1e293b, #020617);
        color: #f8fafc;
    }

    /* 3. Remove padding from top */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 0rem !important;
    }

    /* 4. Professional Glass Cards */
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px);
        border-radius: 20px !important;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        padding: 25px !important;
    }

    /* 5. Custom Button Styles */
    .stButton>button {
        border-radius: 12px !important;
        height: 3.5rem !important;
        font-weight: 700 !important;
        letter-spacing: 1px !important;
        transition: all 0.4s ease-in-out !important;
    }

    /* Start Recognition Button (Neon Blue) */
    button[kind="primary"] {
        background: linear-gradient(135deg, #00d2ff 0%, #3a7bd5 100%) !important;
        border: none !important;
        box-shadow: 0 0 15px rgba(0, 210, 255, 0.4) !important;
    }
    button[kind="primary"]:hover {
        transform: scale(1.03);
        box-shadow: 0 0 25px rgba(0, 210, 255, 0.6) !important;
    }

    /* Delete Button Styling */
    .delete-btn button {
        background: rgba(220, 38, 38, 0.1) !important;
        border: 1px solid #ef4444 !important;
        color: #f87171 !important;
    }
    .delete-btn button:hover {
        background: #dc2626 !important;
        color: white !important;
        box-shadow: 0 0 20px rgba(220, 38, 38, 0.4) !important;
    }

    /* 6. Sidebar Customization */
    [data-testid="stSidebar"] {
        background-color: #020617 !important;
        border-right: 1px solid rgba(255,255,255,0.05);
    }

    /* Table & Dataframe Styling */
    .stDataFrame {
        background: rgba(255, 255, 255, 0.02);
        border-radius: 15px;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATABASE FUNCTIONS
# ─────────────────────────────────────────────
def get_all_data():
    if not os.path.exists(DB_PATH): return pd.DataFrame()
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT id as ID, teacher_name as Teacher, date as Date, time as Time FROM attendance ORDER BY date DESC, time DESC", conn)
    conn.close()
    return df

def delete_all_records():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM attendance")
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #60a5fa;'>ADMIN PRO</h2>", unsafe_allow_html=True)
    st.image("https://cdn-icons-png.flaticon.com/512/3429/3429151.png", width=100)
    st.markdown("---")
    
    st.subheader("📷 System Engine")
    if 'camera_process' not in st.session_state: st.session_state.camera_process = None

    if st.session_state.camera_process is None:
        if st.button("▶ START RECOGNITION", use_container_width=True, type="primary"):
            st.session_state.camera_process = subprocess.Popen(["python", "recognize.py"])
            st.rerun()
    else:
        if st.button("🛑 STOP RECOGNITION", use_container_width=True):
            st.session_state.camera_process.terminate()
            st.session_state.camera_process = None
            st.rerun()
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.subheader("🧹 Maintenance")
    st.markdown('<div class="delete-btn">', unsafe_allow_html=True)
    if st.button("DELETE ALL RECORDS", use_container_width=True):
        delete_all_records()
        st.success("Records Purged.")
        time.sleep(1)
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# MAIN DASHBOARD
# ─────────────────────────────────────────────
st.title("AI Powered Teacher Live Face Attendance System")
st.markdown("<p style='font-size: 1.2rem; opacity: 0.8;'>Neural-Linked Intelligent Attendance Monitoring</p>", unsafe_allow_html=True)

df_full = get_all_data()

# Metrics Row
col1, col2, col3, col4 = st.columns(4)
with col1: st.metric("Today's Presence", len(df_full[df_full['Date'] == date.today().isoformat()]) if not df_full.empty else 0)
with col2: st.metric("Unique Teachers", df_full['Teacher'].nunique() if not df_full.empty else 0)
with col3: st.metric("System Engine", "ACTIVE" if st.session_state.camera_process else "OFFLINE")
with col4: st.metric("Lifetime Logs", len(df_full))

st.markdown("<br>", unsafe_allow_html=True)

# Main Section
c1, c2 = st.columns([3, 1])
with c1:
    st.subheader("📋 Real-Time Activity Log")
    if not df_full.empty:
        st.dataframe(df_full, use_container_width=True, hide_index=True)
    else:
        st.info("System is ready. Awaiting detection...")

with c2:
    st.subheader("🛡️ Info")
    st.info("System uses Facenet AI for 99.2% accuracy. Multiple faces supported.")
    if not df_full.empty:
        csv = df_full.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Generate Report", data=csv, file_name="Report.csv", use_container_width=True)

st.markdown("---")
st.markdown("<center><p style='opacity:0.4; font-size: 0.8rem;'>EDUDATA AI PRO v3.0 | SECURE BIOMETRIC LOGGING</p></center>", unsafe_allow_html=True)