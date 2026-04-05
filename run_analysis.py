import pandas as pd
import json
import warnings
warnings.filterwarnings('ignore')

from utils.data_generator import generate_asset_inventory
from utils.threat_ingestion import fetch_cisa_kev, fetch_mitre_data
from utils.risk_engine import run_monte_carlo

def run():
    print("Generating assets...")
    generate_asset_inventory()
    
    print("Fetching CISA...")
    cisa_kev = fetch_cisa_kev()
    
    print("Fetching MITRE...")
    threat_trends = fetch_mitre_data()
    
    assets_df = pd.read_csv('data/internal_business_assets.csv')
    
    # Run A
    df_a = run_monte_carlo(assets_df, 0.0)
    
    # Run B 
    df_b = run_monte_carlo(assets_df, 0.70)
    
    total_gross_a = df_a['90th_Gross_Loss'].sum()
    
    bu_gross = df_a.groupby('Business_Unit')['90th_Gross_Loss'].sum()
    top_bu = bu_gross.idxmax()
    top_bu_val = bu_gross.max()
    
    kev_exposures = df_a[df_a['CVE_ID'].isin(cisa_kev)]
    active_threats = kev_exposures[['Business_Unit', 'CVE_ID', 'Server_Name']].to_dict('records')
    
    total_net_a = df_a['90th_Net_Loss'].sum()
    total_net_b = df_b['90th_Net_Loss'].sum()
    roi = total_net_a - total_net_b
    
    print("=== BEGIN OUTPUT ===")
    print(f"Total Gross A: {total_gross_a}")
    print(f"Top BU: {top_bu} ({top_bu_val})")
    print(f"Active CISA Vulnerabilities: {active_threats}")
    print(f"Threat Actors from API: {list(threat_trends.keys())}")
    print(f"Total Net A: {total_net_a}")
    print(f"Total Net B: {total_net_b}")
    print(f"Net ROI: {roi}")

if __name__ == "__main__":
    run()
