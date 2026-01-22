import pandas as pd

# load dataset
df = pd.read_csv("data/raw/sample_submission.csv")

# show first 5 rows
print(df.head())

# show column names
print("\nCOLUMNS:")
print(df.columns)