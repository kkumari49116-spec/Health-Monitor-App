import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd

st.title("🏥 Remote Health Monitoring Dashboard")

st.sidebar.header("Patient Controls")
st.sidebar.write("मरीज का डेटा यहाँ से बदलें:")

heart_rate = st.sidebar.slider("Heart Rate (BPM)", 50, 150, 72)
spo2 = st.sidebar.slider("Oxygen Level (SpO2 %)", 80, 100, 98)
temp = st.sidebar.slider("Body Temperature (°F)", 96.0, 105.0, 98.6)

st.subheader("Live Vitals Status")
col1, col2, col3 = st.columns(3)
col1.metric("❤️ Heart Rate", f"{heart_rate} BPM", heart_rate-72)
col2.metric("💧 SpO2 Level", f"{spo2} %", spo2-95)
col3.metric("🌡️ Temperature", f"{temp} °F", temp-98.6)

st.divider()
st.subheader("📊 Health Trends Analysis")

chart_data = pd.DataFrame({
    'Time': range(1, 21),
    'Heart Rate': np.random.normal(heart_rate, 5, 20)
})

fig = go.Figure()
fig.add_trace(go.Scatter(x=chart_data['Time'], y=chart_data['Heart Rate'], mode='lines+markers', name='Heart Rate'))
fig.update_layout(title='Real-time Heart Rate Variation', xaxis_title='Time (s)', yaxis_title='BPM')
st.plotly_chart(fig, use_container_width=True)

st.divider()
if spo2 < 90:
    st.error("🚨 ALERT: Oxygen level is CRITICAL! Send Ambulance.")
elif heart_rate > 120:
    st.warning("⚠️ WARNING: High Heart Rate detected.")
else:
    st.success("✅ Patient is Stable.")