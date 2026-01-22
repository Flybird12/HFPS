import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

print("Loading clean HFPS data...")

# Load processed data
df = pd.read_csv("data/processed/clean_burnout.csv")

print("Data shape:", df.shape)
print("Columns:", df.columns)

# Features and target
X = df.drop("Risk", axis=1)
y = df["Risk"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Training Random Forest model...")

# Train model
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=6,
    random_state=42
)

model.fit(X_train, y_train)

# Test model
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)

print("✅ Model Accuracy:", round(acc * 100, 2), "%")
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save model
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/hfps_model.pkl")

print("✅ HFPS model saved to models/hfps_model.pkl")