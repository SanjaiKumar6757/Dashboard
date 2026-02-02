import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import os

# --- 1. Geofence Logic ---

# Define a simple polygon for the farm (Example coordinates)
# In a real app, this might come from a config or DB
FARM_BOUNDARY = [
    (11.125, 78.655),
    (11.125, 78.645),
    (11.115, 78.645),
    (11.115, 78.655)
]

def point_in_polygon(x, y, poly):
    """
    Ray-casting algorithm to check if point (x, y) is inside polygon.
    x = lat, y = lng
    """
    n = len(poly)
    inside = False
    p1x, p1y = poly[0]
    for i in range(n + 1):
        p2x, p2y = poly[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside

def check_geofence(lat, lng):
    return point_in_polygon(lat, lng, FARM_BOUNDARY)

# --- 2. AI Inference (Behavior Classification) ---

MODEL_FILE = "behavior_model.pkl"
SCALER_FILE = "scaler.pkl"

def train_dummy_model():
    """Train a simple model on startup if not exists."""
    # Synthetic data: [temp, movement] -> label
    # Labels: 0=Resting, 1=Grazing, 2=Distress
    X = np.array([
        [37.0, 0.1], [37.2, 0.0], [36.8, 0.2],  # Resting (Low movement, normal temp)
        [38.5, 1.5], [38.2, 1.2], [39.0, 1.8],  # Grazing (Moderate movement, higher temp)
        [39.5, 4.5], [40.0, 5.0], [41.0, 0.1],  # Panic/Sick (High movement OR High temp + low movement)
    ])
    y = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2])

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = RandomForestClassifier(n_estimators=10, random_state=42)
    clf.fit(X_scaled, y)

    joblib.dump(clf, MODEL_FILE)
    joblib.dump(scaler, SCALER_FILE)
    print("Dummy behavior model trained and saved.")

def load_or_train_model():
    if not os.path.exists(MODEL_FILE):
        train_dummy_model()
    
    clf = joblib.load(MODEL_FILE)
    scaler = joblib.load(SCALER_FILE)
    return clf, scaler

# Load model globally
clf, scaler = load_or_train_model()
LABELS = {0: "Resting", 1: "Grazing", 2: "Panic/Distress"}

def predict_behavior(temp, movement):
    """Predict animal behavior based on telemetry."""
    features = np.array([[temp, movement]])
    features_scaled = scaler.transform(features)
    prediction = clf.predict(features_scaled)[0]
    return LABELS[prediction]
