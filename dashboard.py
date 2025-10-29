import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

# === PAGE CONFIG ===
st.set_page_config(page_title="MTN MoMoScamAlert", layout="wide", page_icon="Ghana")

# === MATERIAL 3 CSS ===
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap');
    .main { background: linear-gradient(135deg, #0f0f0f 0%, #1a1a1a 100%); color: #e0e0e0; font-family: 'Roboto', sans-serif; }
    .title { font-size: 3.5rem !important; font-weight: 700; background: linear-gradient(90deg, #D4AF37, #FFD700, #C41E3A); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-align: center; }
    .metric-card { background: rgba(30,30,30,0.8); backdrop-filter: blur(10px); border-radius: 16px; padding: 1.5rem; border: 1px solid rgba(255,255,255,0.1); box-shadow: 0 8px 32px rgba(0,0,0,0.3); transition: all 0.3s; }
    .metric-card:hover { transform: translateY(-5px); box-shadow: 0 16px 40px rgba(212,175,55,0.2); border-color: #D4AF37; }
    .metric-label { color: #aaa; font-size: 0.9rem; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; }
    .metric-value { font-size: 2.2rem; font-weight: 700; color: #FFD700; }
    .stDownloadButton > button { background: linear-gradient(45deg, #C41E3A, #D4AF37); color: white; border: none; border-radius: 12px; padding: 0.6rem 1.2rem; font-weight: 600; }
    .stDownloadButton > button:hover { transform: scale(1.05); box-shadow: 0 8px 20px rgba(212,175,55,0.4); }
</style>
""", unsafe_allow_html=True)

# === CITY COORDS ===
city_coords = {
    "Kasoa": (5.5302, -0.4167), "Accra": (5.6037, -0.1870), "Kumasi": (6.6666, -1.6163),
    "Tema": (5.6667, -0.0166), "Takoradi": (4.9033, -1.7670), "Tamale": (9.4034, -0.8424),
    "Cape Coast": (5.1315, -1.2795), "Ho": (6.6115, 0.4713), "Sunyani": (7.3343, -2.3125),
    "Unknown": (5.6037, -0.1870)
}

# === LOAD SCAMS SAFELY ===
@st.cache_data(ttl=60)
def load_scams():
    if not os.path.exists('scams.json'):
        return pd.DataFrame()
    
    scams = []
    with open('scams.json', 'r') as f:
        for line in f:
            if line.strip():
                try:
                    data = json.loads(line)
                    loc = data.get('location', 'Unknown')
                    lat, lon = city_coords.get(loc, city_coords["Unknown"])
                    data.update({'latitude': lat, 'longitude': lon})
                    scams.append(data)
                except:
                    continue
    return pd.DataFrame(scams)

df = load_scams()

# === HEADER ===
st.markdown('<h1 class="title">MoMoScamAlert</h1>', unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#ed0c0c;'>Real-time Mobile Money Fraud Tracker in Ghana</p>", unsafe_allow_html=True)

# === MAIN ===
if df.empty:
    col1, col2, col3 = st.columns(3)
    with col2:
        st.markdown("""
        <div style="text-align:center; padding:3rem; background:rgba(30,30,30,0.8); border-radius:16px;">
            <h2>No Scams Yet</h2>
            <p>Run <code>bot.py</code> to start tracking!</p>
        </div>
        """, unsafe_allow_html=True)
else:
    # === METRICS ===
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"<div class='metric-card'><div class='metric-label'>Total Scams</div><div class='metric-value'>{len(df)}</div></div>", unsafe_allow_html=True)
    with col2:
        top_phone = df['phone'].value_counts().head(1).index[0] if 'phone' in df.columns and not df['phone'].empty else "N/A"
        st.markdown(f"<div class='metric-card'><div class='metric-label'>Top Scammer</div><div class='metric-value'>{top_phone}</div></div>", unsafe_allow_html=True)
    with col3:
        top_city = df['location'].value_counts().head(1).index[0] if 'location' in df.columns and not df['location'].empty else "N/A"
        st.markdown(f"<div class='metric-card'><div class='metric-label'>Hotspot</div><div class='metric-value'>{top_city}</div></div>", unsafe_allow_html=True)
    with col4:
        today_count = len(df) if not df.empty else 0
        st.markdown(f"<div class='metric-card'><div class='metric-label'>Active Today</div><div class='metric-value'>{today_count}</div></div>", unsafe_allow_html=True)

    # === MAP ===
    st.markdown("### Live Scam Map")
    map_data = df[['latitude', 'longitude', 'phone', 'user']].copy()
    map_data['size'] = 60
    st.map(map_data)

    # === TABLE ===
    st.markdown("### Latest Reports")
    cols = ['location', 'phone', 'user']
    if 'link' in df.columns:
        df['link'] = df['link'].apply(lambda x: f"[View]({x})")
        cols.append('link')
    st.dataframe(df[cols].tail(10), use_container_width=True)

    # === DOWNLOAD ===
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download Report", csv, f"momo_scams_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv")

# === SIDEBAR ===
with st.sidebar:
    st.image("https://flagcdn.com/256x192/gh.png", use_container_width=True)  # ← FIXED HERE
    st.markdown("## MoMoScamAlert")
    st.success("Bot: LIVE")
    st.info(f"Update: {datetime.now().strftime('%H:%M')}")
    st.markdown("### VIP – GHS 200/mo")
    st.markdown("[DM @MoMoScamBotGH](https://x.com/YourHandle)")
