import pandas as pd
import numpy as np
import os

def generate_asset_inventory():
    os.makedirs('data', exist_ok=True)
    np.random.seed(42)

    business_units = ['HR', 'Finance', 'Supply Chain', 'R&D', 'Sales']
    
    data = []
    
    for bu in business_units:
        for i in range(1, 4):
            server_name = f"{bu}-SRV-{i:02d}"
            data_type = np.random.choice(['PII', 'PCI', 'IP', 'General'])
            
            if data_type == 'PII':
                compliance_scope = 'GDPR'
            elif data_type == 'PCI':
                compliance_scope = 'PCI-DSS'
            else:
                compliance_scope = 'None'
                
            annual_unit_revenue = np.random.randint(50_000_000, 500_000_001)
            hourly_downtime_cost = np.random.randint(10_000, 250_001)
            record_volume = np.random.randint(10_000, 5_000_001)
            
            cve_id = np.random.choice(['CVE-2023-44487', 'CVE-2021-44228', 'CVE-2024-21412', 'CVE-2023-20198', 'None'])
            
            if cve_id == 'None':
                epss_score = 0.00
            else:
                epss_score = round(np.random.uniform(0.01, 0.95), 2)
            
            data.append({
                'Business_Unit': bu,
                'Server_Name': server_name,
                'Data_Type': data_type,
                'Compliance_Scope': compliance_scope,
                'Annual_Unit_Revenue': annual_unit_revenue,
                'Hourly_Downtime_Cost': hourly_downtime_cost,
                'Record_Volume': record_volume,
                'CVE_ID': cve_id,
                'EPSS_Score': epss_score
            })
            
    df = pd.DataFrame(data)
    output_path = os.path.join('data', 'internal_business_assets.csv')
    df.to_csv(output_path, index=False)
    print(f"Data successfully generated and saved to {output_path}")

if __name__ == "__main__":
    generate_asset_inventory()
