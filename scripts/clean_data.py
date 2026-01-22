import pandas as pd
import os

print("Loading real burnout dataset...")

df = pd.read_csv("data/raw/burnout.csv")

print("Before cleaning:", df.shape)

# Drop missing values
df = df.dropna()

print("After cleaning:", df.shape)

# Rename columns for easier coding
df = df.rename(columns={
    "Resource Allocation": "Workload",
    "Mental Fatigue Score": "Mental_Fatigue",
    "WFH Setup Available": "WFH",
    "Company Type": "Company_Type"
})

# Convert WFH Yes/No to 1/0  🔥 IMPORTANT FIX
df["WFH"] = df["WFH"].map({"Yes": 1, "No": 0})

# Select useful behavioral features
features = [
    "Workload",
    "Mental_Fatigue",
    "Designation",
    "WFH"
]

df = df[features]

# -----------------------------
# CREATE HFPS RISK LABEL
# -----------------------------
df["Risk"] = 0

df.loc[
    (df["Mental_Fatigue"] > 6.5) & (df["Workload"] > 5),
    "Risk"
] = 1

# Ensure processed folder exists
os.makedirs("data/processed", exist_ok=True)

# Save clean HFPS dataset
df.to_csv("data/processed/clean_burnout.csv", index=False)

print("✅ HFPS clean_burnout.csv recreated successfully!")