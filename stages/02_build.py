import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import os
import glob
import zipfile

def build_brick():
    download_dir = "download"
    brick_dir = "brick"
    os.makedirs(brick_dir, exist_ok=True)
    
    # Check for zip files and extract if not already extracted
    # (Assuming download stage or previous run handled it, but let's be safe)
    if not os.path.exists(os.path.join(download_dir, "combined_dataset.csv")):
        zip_files = glob.glob(os.path.join(download_dir, "*.zip"))
        for zf in zip_files:
            print(f"Extracting {zf}...")
            with zipfile.ZipFile(zf, 'r') as zip_ref:
                zip_ref.extractall(download_dir)
            
    # Load main dataset
    main_file = os.path.join(download_dir, "combined_dataset.csv")
    if not os.path.exists(main_file):
         # Try to find it recursively
        found = False
        for root, dirs, files in os.walk(download_dir):
            if "combined_dataset.csv" in files:
                main_file = os.path.join(root, "combined_dataset.csv")
                found = True
                break
        if not found:
            raise Exception("combined_dataset.csv not found")

    print(f"Loading {main_file}")
    df = pd.read_csv(main_file)
    
    # Load test split
    test_file = os.path.join(os.path.dirname(main_file), "balanced_test.csv")
    if os.path.exists(test_file):
        print(f"Loading {test_file}")
        test_df = pd.read_csv(test_file)
        if "Code" in test_df.columns and "Code" in df.columns:
            test_codes = set(test_df["Code"])
            df["split"] = df["Code"].apply(lambda x: "test" if x in test_codes else "train")
    
    # Clean up column names
    df.columns = df.columns.astype(str)
    
    # Rename key columns for standardization if possible
    # SMILES is already "SMILES"
    
    output_path = os.path.join(brick_dir, "multimodal_ld50.parquet")
    table = pa.Table.from_pandas(df)
    pq.write_table(table, output_path)
    print(f"Wrote {len(df)} records to {output_path}")

if __name__ == "__main__":
    build_brick()
