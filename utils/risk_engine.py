import numpy as np
import pandas as pd

def run_monte_carlo(assets_df, mitigations_applied_percentage):
    """
    Runs a FAIR-aligned Monte Carlo simulation using vectorized NumPy for high performance.
    """
    num_servers = len(assets_df)
    
    # 1. Simulated downtime hours
    # Using np.random.triangular with broadcasting array shape to vectorize 10,000 scenarios for all servers.
    Downtime_Hours_Array = np.random.triangular(left=4, mode=48, right=168, size=(num_servers, 10000))
    
    # Extract 2D arrays to broadcast properly
    Hourly_Downtime_Cost = assets_df['Hourly_Downtime_Cost'].values[:, None]
    Record_Volume = assets_df['Record_Volume'].values[:, None]
    
    # 2. Gross Loss Array Calculation
    Gross_Loss_Array = (Downtime_Hours_Array * Hourly_Downtime_Cost) + (Record_Volume * 165)
    
    # 3. Regulatory Multiplier (GDPR) via Vectorized np.where
    gdpr_condition = (assets_df['Compliance_Scope'] == 'GDPR').values[:, None]
    annual_unit_revenue = assets_df['Annual_Unit_Revenue'].values[:, None]
    
    Gross_Loss_Array = np.where(
        gdpr_condition, 
        Gross_Loss_Array + (0.04 * annual_unit_revenue), 
        Gross_Loss_Array
    )
    
    # 4. Apply Mitigations
    Gross_Loss_Array = Gross_Loss_Array * (1 - mitigations_applied_percentage)
    
    # 5. Cyber Insurance (Net_Loss_Array logic)
    Net_Loss_Array = np.minimum(Gross_Loss_Array, 500000) + np.maximum(0, Gross_Loss_Array - 5000000)
    
    # 6. Extract 90th percentile limit returning an updated DataFrame
    assets_df = assets_df.copy()
    assets_df['90th_Gross_Loss'] = np.percentile(Gross_Loss_Array, 90, axis=1)
    assets_df['90th_Net_Loss'] = np.percentile(Net_Loss_Array, 90, axis=1)
    
    return assets_df
