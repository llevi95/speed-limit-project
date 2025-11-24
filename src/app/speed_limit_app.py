"""
Simple GUI for Speed Limit Prediction
Combines GUI, prediction, and decision logic in one file
"""
import tkinter as tk
from tkinter import ttk
import pickle
import numpy as np
from pathlib import Path
from dotenv import load_dotenv

# Handle both direct execution and module import
try:
    from .air_quality_checker import AirQualityChecker
except ImportError:
    from air_quality_checker import AirQualityChecker

# Load environment variables from .env file
load_dotenv()

# Get project root directory (two levels up from this file)
PROJECT_ROOT = Path(__file__).parent.parent.parent

class SpeedLimitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Speed Limit Management System")
        self.root.geometry("650x600")

        # Load model
        model_path = PROJECT_ROOT / 'models/model.pkl'
        print(f"Loading model from: {model_path}")
        with open(model_path, 'rb') as f:
            self.model_data = pickle.load(f)
            self.model = self.model_data['model']
            self.scaler = self.model_data['scaler']

        # Initialize air quality checker (starts in test mode by default)
        # Set test_mode=False once you have API keys in .env file
        self.air_quality_checker = AirQualityChecker(test_mode=False)

        # Create GUI elements
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        tk.Label(self.root, text="Speed Limit Predictor", font=("Arial", 16)).pack(pady=10)
        
        # Input frame
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=20)
        
        # Sensor inputs
        self.sensors = {}
        sensor_configs = [
            ("Temperature (°C)", "temp", -10, 20, 3),
            ("Light (millilux)", "light", 0, 120000, 28000),
            ("Water (micrometers)", "water", 0, 2500, 0),
            ("Humidity (%)", "humidity", 70, 100, 81),
            ("Hour", "hour", 0, 23, 12)
        ]

        for i, (label, key, min_val, max_val, default) in enumerate(sensor_configs):
            tk.Label(input_frame, text=label).grid(row=i, column=0, padx=5, pady=5, sticky='w')
            # Use appropriate resolution for each slider
            if key == 'light':
                resolution = 100  # 100 millilux increments
            elif key == 'water':
                resolution = 10   # 10 micrometer increments
            else:
                resolution = 1
            slider = tk.Scale(input_frame, from_=min_val, to=max_val, orient='horizontal',
                            length=300, resolution=resolution)
            slider.set(default)
            slider.grid(row=i, column=1, padx=5, pady=5)
            self.sensors[key] = slider
        
        # Predict button
        tk.Button(self.root, text="Calculate Speed Limit", command=self.predict,
                 bg="#0052CC", fg="white", font=("Arial", 12, "bold")).pack(pady=20)
        
        # Results frame
        self.result_frame = tk.Frame(self.root, bg="lightgray", relief='sunken', borderwidth=2)
        self.result_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        # Result labels
        self.speed_label = tk.Label(self.result_frame, text="Speed Limit: --",
                                    font=("Arial", 20), bg="lightgray")
        self.speed_label.pack(pady=10)

        self.reason_label = tk.Label(self.result_frame, text="",
                                     font=("Arial", 12), bg="lightgray")
        self.reason_label.pack(pady=5)

        self.conditions_label = tk.Label(self.result_frame, text="",
                                         font=("Arial", 10), bg="lightgray")
        self.conditions_label.pack(pady=5)

        # Air quality label
        self.air_quality_label = tk.Label(self.result_frame, text="",
                                          font=("Arial", 10), bg="lightgray", fg="black")
        self.air_quality_label.pack(pady=5)
    
    def predict(self):
        # Get sensor values
        temp = self.sensors['temp'].get()
        light = self.sensors['light'].get()
        water = self.sensors['water'].get()
        humidity = self.sensors['humidity'].get()
        hour = self.sensors['hour'].get()

        # Check conditions
        # Dark when illuminance < 500 millilux
        # Black ice when water > 1000 micrometers AND temp < 0°C
        is_dark = 1 if light < 500 else 0
        black_ice_risk = 1 if (water > 1000 and temp < 0) else 0

        # Decision logic
        if is_dark or black_ice_risk:
            # Use neural network
            features = np.array([[temp, light, water, humidity, is_dark, black_ice_risk, hour]])
            features_scaled = self.scaler.transform(features)
            speed_limit = self.model.predict(features_scaled)[0]

            # Round to nearest valid speed
            valid_speeds = [40, 50, 60, 70, 80]
            speed_limit = min(valid_speeds, key=lambda x: abs(x - speed_limit))

            reason = "Neural Network Prediction"
            if is_dark and black_ice_risk:
                condition = "⚠️ Dark AND Black Ice Risk"
            elif is_dark:
                condition = "🌙 Dark Conditions"
            else:
                condition = "❄️ Black Ice Risk"

            # Safety override for black ice conditions
            if black_ice_risk:
                if is_dark:
                    # Extreme danger: dark + ice
                    speed_limit = min(speed_limit, 40)
                    reason = "Safety Override (Dark + Ice)"
                else:
                    # High danger: ice only
                    speed_limit = min(speed_limit, 50)
                    reason = "Safety Override (Black Ice)"
        else:
            # Good conditions - default speed
            speed_limit = 80
            reason = "Good Conditions"
            condition = "✓ No hazards detected"

        # Check air quality and apply LLM decision
        try:
            aq_result = self.air_quality_checker.check_and_adjust_speed_limit(speed_limit)

            # Get air quality info
            aqi = aq_result['air_quality']['aqi']
            aqi_text = ['Good', 'Fair', 'Moderate', 'Poor', 'Very Poor'][aqi - 1] if 1 <= aqi <= 5 else 'Unknown'

            # Apply air quality decision
            if aq_result['decision']['should_reduce']:
                speed_limit = aq_result['final_speed_limit']
                reason = f"{reason} + Air Quality Reduction"
                air_quality_info = f"🌫️ Air Quality: {aqi_text} (AQI {aqi}) - Reduced by {aq_result['decision']['reduction_amount']} km/h"
                air_quality_reasoning = f"LLM: {aq_result['decision']['reasoning']}"
            else:
                air_quality_info = f"✓ Air Quality: {aqi_text} (AQI {aqi}) - No reduction needed"
                air_quality_reasoning = f"LLM: {aq_result['decision']['reasoning']}"

        except Exception as e:
            # Fallback if air quality check fails
            air_quality_info = f"⚠️ Air Quality check unavailable ({str(e)[:30]}...)"
            air_quality_reasoning = ""

        # Update display
        self.speed_label.config(text=f"Speed Limit: {speed_limit} km/h")
        self.reason_label.config(text=f"Decision: {reason}")
        self.conditions_label.config(text=f"Status: {condition}")
        self.air_quality_label.config(text=f"{air_quality_info}\n{air_quality_reasoning}")
        
        # Color code based on speed with proper contrast
        if speed_limit <= 50:
            bg_color = "#C41E3A"  # Dark red
            fg_color = "white"
        elif speed_limit <= 60:
            bg_color = "#FFC300"  # Gold/amber
            fg_color = "black"
        else:
            bg_color = "#2D7A2E"  # Dark green
            fg_color = "white"

        self.result_frame.config(bg=bg_color)
        self.speed_label.config(bg=bg_color, fg=fg_color)
        self.reason_label.config(bg=bg_color, fg=fg_color)
        self.conditions_label.config(bg=bg_color, fg=fg_color)
        self.air_quality_label.config(bg=bg_color, fg=fg_color)

if __name__ == "__main__":
    root = tk.Tk()
    app = SpeedLimitApp(root)
    root.mainloop()