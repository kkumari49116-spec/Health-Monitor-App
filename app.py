import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime
import plotly.graph_objects as go

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="AI Remote Health Monitor",
    page_icon="🏥",
    layout="wide"
)

st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .critical-alert { padding: 20px; border-radius: 10px; background-color: #ff4b4b; color: white; font-weight: bold; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

# --- DATA SIMULATION ENGINE ---
def generate_vitals(prev_hr, prev_bp_s, prev_bp_d, prev_spo2):
    """
    Simulates physiological data using a random walk to ensure 
    temporal continuity (values don't jump erratically).
    """
    # Heart Rate: 60-100 BPM base
    hr = prev_hr + np.random.uniform(-2, 2)
    hr = np.clip(hr, 45, 130)
    
    # Blood Pressure: 120/80 base
    bp_s = prev_bp_s + np.random.uniform(-1.5, 1.5)
    bp_d = prev_bp_d + np.random.uniform(-1, 1)
    bp_s = np.clip(bp_s, 90, 180)
    bp_d = np.clip(bp_d, 60, 110)
    
    # SpO2: 95-100% base (drops are rare but significant)
    spo2 = prev_spo2 + np.random.uniform(-0.5, 0.4)
    spo2 = np.clip(spo2, 85, 100)
    
    return round(hr, 1), round(bp_s, 1), round(bp_d, 1), round(spo2, 1)

def check_alerts(hr, bp_s, bp_d, spo2):
    """AI Logic to detect critical clinical events."""
    alerts = []
    if spo2 < 92:
        alerts.append(f"🚨 CRITICAL: Low Oxygen Saturation ({spo2}%)")
    if bp_s > 140 or bp_d > 90:
        alerts.append(f"⚠️ ALERT: Hypertension Detected ({int(bp_s)}/{int(bp_d)})")
    if hr > 100:
        alerts.append(f"⚠️ ALERT: Tachycardia Detected ({int(hr)} BPM)")
    if hr < 50:
        alerts.append(f"⚠️ ALERT: Bradycardia Detected ({int(hr)} BPM)")
    return alerts

# --- INITIALIZATION ---
if 'history' not in st.session_state:
    st.session_state.history = pd.DataFrame(columns=['Timestamp', 'HR', 'SYS', 'DIA', 'SpO2'])
    # Initial seed values
    st.session_state.current_vitals = (75.0, 120.0, 80.0, 98.0)

# --- SIDEBAR ---
st.sidebar.title("🏥 MD-Portal v1.0")
st.sidebar.info("Monitoring Patient: **John Doe (Age: 78)**")
patient_id = st.sidebar.text_input("Patient ID", value="PT-8829")
st.sidebar.markdown("---")
update_speed = st.sidebar.slider("Refresh Rate (seconds)", 0.5, 5.0, 1.0)
simulation_active = st.sidebar.toggle("Start Live Feed", value=True)

# --- MAIN DASHBOARD ---
st.title("Remote Health Monitoring System")
st.subheader("Real-Time Geriatric Vital Sign Analysis")

# Placeholder for dynamic content
alert_placeholder = st.empty()
metric_row = st.columns(4)
chart_placeholder = st.empty()

# --- LIVE LOOP ---
if simulation_active:
    while True:
        # Generate new data
        new_hr, new_sys, new_dia, new_spo2 = generate_vitals(*st.session_state.current_vitals)
        st.session_state.current_vitals = (new_hr, new_sys, new_dia, new_spo2)
        
        # Update History
        new_entry = {
            'Timestamp': datetime.now().strftime("%H:%M:%S"),
            'HR': new_hr,
            'SYS': new_sys,
            'DIA': new_dia,
            'SpO2': new_spo2
        }
        st.session_state.history = pd.concat([st.session_state.history, pd.DataFrame([new_entry])], ignore_index=True)
        
        # Keep only the last 30 readings for performance
        if len(st.session_state.history) > 30:
            st.session_state.history = st.session_state.history.iloc[1:]

        # 1. AI Alert System
        alerts = check_alerts(new_hr, new_sys, new_dia, new_spo2)
        with alert_placeholder.container():
            if alerts:
                for alert in alerts:
                    st.error(alert)
            else:
                st.success("✅ All vitals within normal physiological limits.")

        # 2. Metrics Display
        with metric_row[0]:
            st.metric("Heart Rate (BPM)", f"{new_hr}", delta=f"{round(new_hr-75, 1)}", delta_color="inverse")
        with metric_row[1]:
            st.metric("Blood Pressure", f"{int(new_sys)}/{int(new_dia)}", delta=f"{int(new_sys-120)} Sys")
        with metric_row[2]:
            st.metric("Oxygen (SpO2)", f"{new_spo2}%", delta=f"{round(new_spo2-98, 1)}%")
        with metric_row[3]:
            status = "STABLE" if not alerts else "CRITICAL"
            st.metric("Patient Status", status)

        # 3. Visualization
        with chart_placeholder.container():
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=st.session_state.history['Timestamp'], y=st.session_state.history['HR'], name="Heart Rate", line=dict(color='firebrick', width=2)))
            fig.add_trace(go.Scatter(x=st.session_state.history['Timestamp'], y=st.session_state.history['SpO2'], name="SpO2 %", line=dict(color='royalblue', width=2)))
            fig.add_trace(go.Scatter(x=st.session_state.history['Timestamp'], y=st.session_state.history['SYS'], name="Systolic BP", line=dict(color='orange', width=2, dash='dot')))
            
            fig.update_layout(
                title="Historical Trends (Last 30 Readings)",
                xaxis_title="Time",
                yaxis_title="Value",
                height=400,
                margin=dict(l=20, r=20, t=40, b=20),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig, use_container_width=True)

        time.sleep(update_speed)
else:
    st.info("Simulation paused. Toggle 'Start Live Feed' in the sidebar to begin monitoring.")
