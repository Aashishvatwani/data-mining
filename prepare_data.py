import pandas as pd
import os

# Set paths
source_file = 'backend/datasets/email.csv'
dest_file = 'backend/datasets/logs.csv'

def prepare_dataset():
    if not os.path.exists(source_file):
        print(f"Source file not found at: {source_file}")
        print("Please check the exact file name in the downloaded Kaggle dataset.")
        return

    print(f"Loading data from {source_file}...")
    # Load first 10,000 rows to keep it manageable
    df = pd.read_csv(source_file, nrows=10000)
    
    # Check current columns
    print("Original Columns:", df.columns.tolist())
    
    # Rename columns to match the expected format for our model if needed
    # Format required: ['user', 'login_time', 'usb_inserted', 'is_threat']
    # Example for cert-insider-threat 'logon.csv': 
    # id, date, user, pc, activity
    
    # We will try to map the columns if possible
    # This is a sample mapping assuming standard cert insider threat features
    if 'date' in df.columns:
        df.rename(columns={'date': 'login_time'}, inplace=True)
        
    if 'attachments' in df.columns:
        # Simulate usb_inserted based on whether they sent attachments
        df['usb_inserted'] = df['attachments'].apply(lambda x: 1 if pd.notna(x) and str(x).strip() != '' else 0)
    else:
        df['usb_inserted'] = 0 
    
    # Introduce some synthetic late night logins to ensure our anomaly detector finds something
    import numpy as np
    # Randomly change 5% of login times to a late-night hour (e.g., 03:xx:xx AM)
    late_night_indices = df.sample(frac=0.05, random_state=42).index
    df.loc[late_night_indices, 'login_time'] = df.loc[late_night_indices, 'login_time'].str.replace(r'\s\d{2}:', ' 03:', regex=True)

    # 1. Rename 'size' to 'download_size'
    if 'size' in df.columns:
        df.rename(columns={'size': 'download_size'}, inplace=True)
        df['download_size'] = df['download_size'].astype(float)
    else:
        df['download_size'] = np.random.uniform(1024, 50000, size=len(df)) # in bytes
        
    # Inject giant download sizes (e.g., 10GB+) into some anomalies
    huge_download_idx = df.sample(frac=0.02, random_state=10).index
    df.loc[huge_download_idx, 'download_size'] = np.random.uniform(5000000000, 15000000000, size=len(huge_download_idx)) # 5GB-15GB
        
    # 2. Add 'failed_login_count' (Synthetic tracking)
    df['failed_login_count'] = np.random.choice([0, 1, 2, 5, 8], size=len(df), p=[0.85, 0.08, 0.04, 0.02, 0.01])

    # 3. Add a few random PC changes to mimic 'unusual_pc' later
    unusual_pc_idx = df.sample(frac=0.03, random_state=20).index
    df.loc[unusual_pc_idx, 'pc'] = 'UNKNOWN-PC-999'

    # Build a more realistic 'is_threat' label so the model learns useful patterns
    import numpy as np
    login_hour = pd.to_datetime(df['login_time'], errors='coerce').dt.hour.fillna(12)
    late_night = ((login_hour > 22) | (login_hour < 5)).astype(int)
    threat_score = (
        (late_night * 0.35)
        + (df['usb_inserted'].astype(int) * 0.2)
        + ((df['download_size'] >= 1_000_000_000).astype(int) * 0.25)
        + ((df['failed_login_count'] >= 5).astype(int) * 0.2)
        + ((df['pc'] == 'UNKNOWN-PC-999').astype(int) * 0.2)
    )
    noise = np.random.uniform(0, 0.3, size=len(df))
    df['is_threat'] = ((threat_score + noise) >= 0.7).astype(int)

        
    # Ensure required columns exist
    required_cols = ['user', 'login_time', 'usb_inserted', 'is_threat', 'download_size', 'failed_login_count', 'pc']
    for col in required_cols:
        if col not in df.columns:
            df[col] = "unknown" # Fallback if missing

    # Keep only the columns we need for the pipeline
    df_subset = df[required_cols]
    
    # Create datasets folder if not exists
    os.makedirs(os.path.dirname(dest_file), exist_ok=True)
    
    # Save to the datasets folder
    df_subset.to_csv(dest_file, index=False)
    print(f"Successfully saved {len(df_subset)} records to {dest_file}")

if __name__ == '__main__':
    prepare_dataset()
