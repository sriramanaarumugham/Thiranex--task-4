import pandas as pd
import numpy as np

def load_data(filepath):
    df = pd.read_csv(filepath, na_values=["N/A", "", " "])
    print(f"Loaded {len(df)} rows, {len(df.columns)} columns")
    return df

def clean_data(df):
    report = {}

    # --- 1. Duplicates ---
    dupes = df.duplicated().sum()
    df = df.drop_duplicates()
    report["duplicates_removed"] = int(dupes)

    # --- 2. Standardize text columns ---
    for col in ["Name", "Department", "Performance"]:
        df[col] = df[col].str.strip().str.title()

    # --- 3. Missing values ---
    missing_before = df.isnull().sum()

    # Fill numeric columns with median
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    df["Salary"] = pd.to_numeric(df["Salary"], errors="coerce")
    df["Age"] = df["Age"].fillna(df["Age"].median())
    df["Salary"] = df["Salary"].fillna(df["Salary"].median())

    # Fill categorical with mode
    df["Department"] = df["Department"].fillna(df["Department"].mode()[0])
    df["Performance"] = df["Performance"].fillna(df["Performance"].mode()[0])

    # Fill missing Name with placeholder
    df["Name"] = df["Name"].fillna("Unknown")

    # Fill missing JoinDate with a placeholder
    df["JoinDate"] = df["JoinDate"].fillna("Unknown")

    missing_after = df.isnull().sum()
    report["missing_filled"] = {col: int(missing_before[col]) for col in df.columns if missing_before[col] > 0}

    # --- 4. Fix data types ---
    df["Age"] = df["Age"].astype(int)
    df["Salary"] = df["Salary"].astype(int)
    df["ID"] = df["ID"].astype(int)

    # --- 5. Remove invalid rows (e.g. Age out of range) ---
    invalid_age = df[(df["Age"] < 18) | (df["Age"] > 70)].shape[0]
    df = df[(df["Age"] >= 18) & (df["Age"] <= 70)]
    report["invalid_age_removed"] = invalid_age

    report["final_row_count"] = len(df)
    return df, report

def save_clean_data(df, output_path):
    df.to_csv(output_path, index=False)
    print(f"Clean data saved to: {output_path}")

if __name__ == "__main__":
    df = load_data("sample_data.csv")

    print("\n--- Before Cleaning ---")
    print(df.isnull().sum())

    df_clean, report = clean_data(df)

    print("\n--- Cleaning Report ---")
    for k, v in report.items():
        print(f"  {k}: {v}")

    print("\n--- After Cleaning ---")
    print(df_clean.dtypes)
    print(df_clean.head())

    save_clean_data(df_clean, "cleaned_data.csv")
