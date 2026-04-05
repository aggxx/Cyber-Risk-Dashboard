import streamlit as st
import pandas as pd
import json
import plotly.express as px
from utils.threat_ingestion import fetch_cisa_kev
from utils.risk_engine import run_monte_carlo

st.set_page_config(page_title='Cyber Risk Appetite', layout='wide')

@st.cache_data
def load_data():
    # 1. Load internal assets
    assets_df = pd.read_csv('data/internal_business_assets.csv')
    
    # 2. Load threat trends (MITRE mapped data)
    with open('data/real_threat_trends.json', 'r') as f:
        threat_trends = json.load(f)
        
    # 3. Load CISA KEV list
    cisa_kev = fetch_cisa_kev()
    
    return assets_df, threat_trends, cisa_kev

assets_df, threat_trends, cisa_kev = load_data()

st.sidebar.header('Strategy & Controls')

# Selectbox derived from threat trends dictionary keys
actor_choice = st.sidebar.selectbox('Select Threat Actor', options=list(threat_trends.keys()))

# Risk Appetite Slider
appetite_threshold = st.sidebar.slider('Risk Appetite ($)', min_value=1_000_000, max_value=50_000_000, value=10_000_000, step=1_000_000)

# Mitigations Toggles
st.sidebar.subheader("Security Controls")
mfa_enabled = st.sidebar.toggle('Enforce MFA (-30% Risk)')
edr_enabled = st.sidebar.toggle('Deploy EDR (-40% Risk)')

# Total Mitigation Logic
total_mitigation = (0.3 if mfa_enabled else 0) + (0.4 if edr_enabled else 0)

# Run Vectorized Engine
simulated_df = run_monte_carlo(assets_df, total_mitigation)

# Top KPIs Row Math
total_gross_risk = simulated_df['90th_Gross_Loss'].sum()
total_net_risk = simulated_df['90th_Net_Loss'].sum()

unmitigated_risk = total_gross_risk / (1 - total_mitigation) if (1 - total_mitigation) > 0 else 0
risk_mitigated = unmitigated_risk - total_gross_risk

# Abbreviated currency formatter
def format_abbrev(value):
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    elif value >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    elif value >= 1_000:
        return f"${value / 1_000:.1f}K"
    return f"${value:,.0f}"

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Gross Risk (90th Pct)", format_abbrev(total_gross_risk))
with col2:
    st.metric("Total Net Out-of-Pocket", format_abbrev(total_net_risk))
with col3:
    st.metric("Risk Mitigated by Controls", format_abbrev(risk_mitigated))

st.markdown("---")

# Visual 1: Risk Appetite Bar Chart
st.subheader("Business Unit Risk vs Board Appetite")

bu_risk = simulated_df.groupby('Business_Unit')['90th_Net_Loss'].sum().reset_index()
bu_risk['Color'] = bu_risk['90th_Net_Loss'].apply(lambda x: '#ff4b4b' if x > appetite_threshold else '#1f77b4')

fig = px.bar(
    bu_risk, 
    x='Business_Unit', 
    y='90th_Net_Loss',
    template='plotly_dark',
    color='Color',
    color_discrete_map='identity'
)

fig.add_hline(
    y=appetite_threshold, 
    line_dash='dash', 
    line_color='red', 
    annotation_text='Board Risk Appetite'
)

st.plotly_chart(fig, use_container_width=True)

# Visual 2: CISA KEV Drill-Down Matrix
st.subheader('Active Vulnerability Exposures')

kev_exposures = assets_df[assets_df['CVE_ID'].isin(cisa_kev)]

try:
    styled_df = kev_exposures.style.map(lambda _: 'background-color: darkred', subset=['CVE_ID', 'EPSS_Score'])
except AttributeError:
    # Fallback to applymap for pandas < 2.1.0
    styled_df = kev_exposures.style.applymap(lambda _: 'background-color: darkred', subset=['CVE_ID', 'EPSS_Score'])

st.dataframe(styled_df, use_container_width=True)
