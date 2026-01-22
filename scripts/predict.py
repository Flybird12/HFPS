import joblib
import numpy as np

print("Loading HFPS model...")

# Load trained model
model = joblib.load("models/hfps_model.pkl")

def predict_risk(workload, mental_fatigue, designation, wfh):
    data = np.array([[workload, mental_fatigue, designation, wfh]])

    prob = model.predict_proba(data)[0][1]  # probability of Risk = 1

    if prob < 0.3:
        level = "LOW"
    elif prob < 0.6:
        level = "MEDIUM"
    else:
        level = "HIGH"

    return prob, level


# -------------------------
# TEST WITH SAMPLE INPUT
# -------------------------

print("\n--- HFPS TEST PREDICTION ---")

workload = 7          # high workload
mental_fatigue = 8.2 # high fatigue
designation = 2      # job level
wfh = 1               # 1 = Yes, 0 = No

prob, level = predict_risk(workload, mental_fatigue, designation, wfh)

print("Workload:", workload)
print("Mental Fatigue:", mental_fatigue)
print("Designation:", designation)
print("WFH:", wfh)

print("\n🔥 Failure Risk Probability:", round(prob * 100, 2), "%")
print("🚦 Risk Level:", level)