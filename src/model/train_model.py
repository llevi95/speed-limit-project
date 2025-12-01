"""
Train a simple neural network for speed limit prediction
"""
import pickle
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPRegressor

# Get project root directory (two levels up from this file)
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Load processed data
input_path = PROJECT_ROOT / 'processed/processed_data.pkl'
print(f"Loading data from: {input_path}")
with open(input_path, 'rb') as f:
    df = pickle.load(f)

# Prepare features and target
feature_cols = ['temp', 'light', 'water', 'humidity', 'is_dark', 'black_ice_risk', 'hour', 'accidents']
X = df[feature_cols].values
y = df['speed_limit'].values

# Split and scale data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train simple neural network
model = MLPRegressor(
    hidden_layer_sizes=(10, 10),  # Simple 2-layer network
    activation='relu',
    max_iter=1000,
    random_state=42
)
model.fit(X_train_scaled, y_train)

# Evaluate
train_score = model.score(X_train_scaled, y_train)
test_score = model.score(X_test_scaled, y_test)
print(f"Training Score: {train_score:.3f}")
print(f"Test Score: {test_score:.3f}")

# Save model and scaler
output_path = PROJECT_ROOT / 'models/model.pkl'
output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
with open(output_path, 'wb') as f:
    pickle.dump({'model': model, 'scaler': scaler}, f)
print(f"Model saved to: {output_path}")