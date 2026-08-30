import pandas as pd

def clean_deals_data(raw_items):
    """
    Cleans raw item data for the Deals board.
    """
    if not raw_items:
        return pd.DataFrame()
        
    df = pd.DataFrame(raw_items)
    
    # Clean numeric fields
    if "Masked Deal value" in df.columns:
        df["Masked Deal value"] = pd.to_numeric(
            df["Masked Deal value"].astype(str).str.replace(",", "").str.strip(), 
            errors="coerce"
        ).fillna(0)
        
    # Standardize Statuses
    if "Deal Status" in df.columns:
        df["Deal Status"] = df["Deal Status"].astype(str).str.strip()
        # Exclude header noise or invalid labels
        invalid_labels = ["Deal Status", "5", "None", "", "nan"]
        df["Deal Status"] = df["Deal Status"].apply(lambda x: "Unknown" if x in invalid_labels else x)
        
    # Convert dates
    date_cols = ["Close Date (A)", "Tentative Close Date", "Created Date"]
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
            
    return df

def clean_work_orders_data(raw_items):
    """
    Cleans raw item data for the Work Orders board.
    """
    if not raw_items:
        return pd.DataFrame()
        
    df = pd.DataFrame(raw_items)
    
    if "Execution Status" in df.columns:
        df["Execution Status"] = df["Execution Status"].astype(str).str.strip().fillna("Unknown")
        
    # Convert dates
    date_cols = ["Data Delivery Date"]
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
            
    return df