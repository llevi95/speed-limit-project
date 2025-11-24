# Speed Limit Management System

An intelligent highway speed limit control system that combines machine learning, LLM-based decision making, and real-time environmental monitoring to dynamically adjust speed limits for optimal safety.

## Overview

This system implements a smart speed limit controller for highways that considers:
- **Weather conditions** (darkness, black ice risk)
- **Air quality** (real-time AQI data)
- **Near-accident predictions** (neural network)
- **Safety regulations** (formal requirements from specs.txt)

### Key Features

- **Machine Learning**: Neural network trained on sensor data to predict safe speed limits
- **LLM Integration**: Claude AI analyzes air quality data and provides intelligent speed reduction decisions
- **Real-time Monitoring**: Integrates with OpenWeather API for live air quality data
- **Formal Requirements**: Implements REQ1-3 and SPEC1-4 from software engineering specifications
- **GUI Application**: User-friendly Tkinter interface for real-time predictions
- **Test Mode**: Works without API keys using mock data (perfect for development)

## Project Structure

```
SpeedLimit_Project/
├── README.md                           # This file
├── requirements.txt                    # Python dependencies
├── .env.example                        # API key template
├── .env                                # Your API keys (not in git)
├── .gitignore                          # Git ignore rules
├── run_all.py                          # Main entry point - runs everything
├── specs.txt                           # Formal requirements (REQ1-3, SPEC1-4)
│
├── data/                               # Raw CSV data files
│   ├── Case_Study_Speed_Limit_SensorReadingsYearN_V100.csv
│   └── Case_Study_Speed_Limit_AccidentsYearN_V100.csv
│
├── src/                                # Source code
│   ├── data/                           # Data processing
│   │   └── prepare_data.py            # CSV → cleaned + engineered features
│   ├── model/                          # Machine learning
│   │   └── train_model.py             # Train neural network
│   └── app/                            # Application
│       ├── speed_limit_app.py         # GUI application
│       └── air_quality_checker.py     # Air quality + LLM integration
│
├── processed/                          # Processed data (generated)
│   └── processed_data.pkl             # Cleaned hourly features
│
├── models/                             # Trained models (generated)
│   └── model.pkl                      # Neural network + scaler
│
└── tests/                              # Test files (optional)
    └── test_*.py                      # Various test scripts
```

## Quick Start

### Option 1: Run Everything (Recommended)

```bash
# Clone or navigate to project directory
cd SpeedLimit_Project

# Run the complete pipeline
python run_all.py
```

This will:
1. Create virtual environment (if needed)
2. Install dependencies
3. Process raw data
4. Train neural network
5. Launch GUI application

### Option 2: Manual Step-by-Step

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Process data
python src/data/prepare_data.py

# 4. Train model
python src/model/train_model.py

# 5. Launch application
python src/app/speed_limit_app.py
```

## Requirements Implementation

The system implements formal software engineering requirements:

### REQ1: Dark/Ice Speed Reduction
> When it is dark or there is danger of black ice the speed limit on the highway shall be reduced in such a way that there will be on average at most one near-accident per hour.

**Implementation**: Neural network (src/model/train_model.py) learns from historical sensor data and near-accidents

### REQ2: Air Quality Speed Reduction
> When poor air quality is predicted the speed limit on the highway shall be reduced in an appropriate way.

**Implementation**: LLM-based decision making (src/app/air_quality_checker.py) with OpenWeather API

### REQ3: Default Speed Limit
> If there is no reason to reduce the speed limit because of REQ1 or REQ2, it is set to 80 km/h.

**Implementation**: Decision logic (src/app/speed_limit_app.py:138)

### Specifications

- **SPEC1**: Dark when illuminance < 500 millilux (implemented: line 104)
- **SPEC2**: Black ice when water > 1000 micrometers AND temp < 0°C (implemented: line 105)
- **SPEC3**: Neural network learns weather → speed limit → accidents relationship
- **SPEC4**: Near-accident = car skidding or getting too close to obstacles

## Setting Up Real API Integration

The system works in **TEST MODE** by default using mock data. To enable real APIs:

### Step 1: Get API Keys (Both Free!)

**OpenWeather API** (Air Quality Data):
1. Go to [https://openweathermap.org/api](https://openweathermap.org/api)
2. Sign up for free account
3. Copy your API key
4. Free tier: 1,000 calls/day

**Anthropic API** (LLM Decisions):
1. Go to [https://console.anthropic.com/](https://console.anthropic.com/)
2. Sign up for free account
3. Navigate to "API Keys" and create one
4. Free tier: $5 credit (~5,000 predictions)

### Step 2: Configure Environment

```bash
# Copy example file
cp .env.example .env

# Edit .env and add your keys
OPENWEATHER_API_KEY=your_actual_openweather_key_here
ANTHROPIC_API_KEY=your_actual_anthropic_key_here
```

**Important**: Never commit `.env` to git! It's already in `.gitignore`.

### Step 3: Enable Real API Mode

Open `src/app/speed_limit_app.py` and find line 35:

```python
self.air_quality_checker = AirQualityChecker(test_mode=False)
```

Change `test_mode=True` to `test_mode=False`.

### Step 4: Run

```bash
python run_all.py
```

## Architecture

### Data Pipeline

```
Raw CSV Files → Data Cleaning → Feature Engineering → Processed Data
                    ↓                    ↓                  ↓
             Remove duplicates    Extract features    processed_data.pkl
             Handle missing       - temp, light
             Validate ranges      - water, humidity
             Remove outliers      - is_dark, black_ice_risk
```

**Key Innovation**: Per-sensor outlier removal (src/data/prepare_data.py:53-90) instead of global outlier removal. Previous approach incorrectly removed 52% of valid daylight readings!

### ML Pipeline

```
Processed Data → Feature Scaling → Neural Network Training → Model Persistence
                      ↓                    ↓                       ↓
              StandardScaler      MLPRegressor (10,10)       model.pkl
                                  - 2 hidden layers
                                  - ReLU activation
                                  - Train/test split
```

### Decision Pipeline

```
Sensor Input → Feature Extraction → Decision Engine → Final Speed Limit
     ↓              ↓                     ↓                  ↓
   Sliders    [is_dark?]         [Rule-based?]      Apply most
   (GUI)      [black_ice?]        ├─ Yes → 80      restrictive
                                  ├─ No → NN pred    limit
                                  └─ Override?
                                        ↓
                                  [Air Quality]
                                  ├─ Fetch AQI
                                  ├─ LLM decision
                                  └─ Apply reduction
```

### Air Quality + LLM Integration

```
Current Speed → AirQualityChecker → OpenWeather API → AQI Data → Claude LLM → Decision
      ↓               ↓                    ↓              ↓           ↓           ↓
   From NN      test_mode?          PM2.5, PM10     AQI 1-5    JSON output   Reduction
                ├─ True              NO2, O3                    - should_reduce
                │  └─ Mock data                                 - new_limit
                └─ False                                        - reasoning
                   └─ Real API
```

**LLM Prompt Engineering**:
- Temperature=0 for deterministic responses
- Prompt caching for performance (system prompt cached)
- Structured JSON output for reliability
- Rule-based fallback if API fails

## How It Works

### 1. Data Preparation (src/data/prepare_data.py)

- Loads sensor readings and accident data
- **Data cleaning**:
  - Removes duplicates
  - Handles missing values
  - Validates time ranges
  - Per-sensor outlier removal (IQR method)
- **Feature engineering**:
  - Hourly aggregation
  - Weather features (temp, light, water, humidity)
  - Binary features (is_dark, black_ice_risk)
  - Accident counts
- Outputs: `processed/processed_data.pkl`

### 2. Model Training (src/model/train_model.py)

- Loads processed data
- Features: temp, light, water, humidity, is_dark, black_ice_risk, hour
- Target: speed_limit
- Architecture: MLPRegressor (10, 10) neurons
- Standardization: StandardScaler
- Train/test split: 80/20
- Outputs: `models/model.pkl` (model + scaler)

### 3. Application (src/app/speed_limit_app.py)

**GUI Controls**:
- Temperature slider (-10°C to 20°C)
- Light slider (0 to 120,000 millilux)
- Water slider (0 to 2,500 micrometers)
- Humidity slider (70% to 100%)
- Hour slider (0 to 23)

**Decision Logic**:
1. Check if dark (light < 500 millilux)
2. Check if black ice risk (water > 1000 μm AND temp < 0°C)
3. If hazardous conditions:
   - Use neural network prediction
   - Apply safety overrides (max 50 km/h for ice, 40 km/h for dark+ice)
4. Otherwise: Default 80 km/h
5. Check air quality and apply LLM-recommended reductions
6. Display result with color coding (red/amber/green)

### 4. Air Quality Integration (src/app/air_quality_checker.py)

**Features**:
- OpenWeather API client
- Anthropic Claude API client
- Test mode with mock data
- Graceful fallback handling

**LLM Decision Rules** (embedded in system prompt):
- AQI 5 (Very Poor): -30 km/h reduction
- AQI 4 (Poor): -20 km/h reduction
- AQI 3 (Moderate): -10 km/h reduction
- AQI 1-2 (Good/Fair): No reduction
- Additional check: If PM2.5 > 50 or PM10 > 100, consider higher reduction

**Output Format**:
```json
{
  "should_reduce": true,
  "new_speed_limit": 60,
  "reasoning": "Moderate air quality detected, small reduction recommended"
}
```

## Testing

### Test Mode (No API Keys)

The system works perfectly in test mode:

```python
# Already configured by default
checker = AirQualityChecker(test_mode=True)
```

Mock data:
- AQI: 3 (Moderate)
- PM2.5: 25.5 μg/m³
- Reasoning: "[TEST MODE] Moderate air quality..."

### Test Air Quality Module

```bash
python src/app/air_quality_checker.py
```

### Manual GUI Testing

1. Launch: `python src/app/speed_limit_app.py`
2. Test scenarios:
   - **Dark conditions**: Set light < 500
   - **Black ice**: Set water > 1000, temp < 0
   - **Good conditions**: Set light > 500, temp > 0, water < 1000
3. Check air quality decision at bottom of results

## Troubleshooting

### "API key not found" error
- Verify `.env` file exists in project root
- Check API keys (no extra spaces)
- Ensure `test_mode=False` is set

### "Module not found" error
- Run: `pip install -r requirements.txt`
- Check you're in project root directory
- Activate virtual environment

### Data files missing
- Ensure `data/` directory contains CSV files
- Check file names match exactly

### Model not found
- Run data preparation: `python src/data/prepare_data.py`
- Run training: `python src/model/train_model.py`
- Or use: `python run_all.py`

### API calls fail
- Check internet connection
- Verify API keys are active (OpenWeather takes ~10 min to activate)
- Check rate limits not exceeded
- System will fallback to rule-based decisions

## API Costs

For typical usage:
- **OpenWeather**: FREE (1,000 calls/day)
- **Anthropic**: ~$0.001 per prediction with Claude Haiku

With $5 free credit: **~5,000 predictions**

## Future Improvements

Possible enhancements:
- [ ] Location selector in GUI (currently fixed to Vienna)
- [ ] Cache air quality data (reduce API calls)
- [ ] Display detailed pollutant information
- [ ] Air quality history/trends visualization
- [ ] Support multiple LLM providers (OpenAI, Ollama)
- [ ] Configurable reduction thresholds
- [ ] Real-time sensor integration
- [ ] Web-based interface
- [ ] Deployment to production highway system

## Technology Stack

- **Python 3.14+**
- **pandas**: Data manipulation
- **numpy**: Numerical operations
- **scikit-learn**: Machine learning (MLPRegressor)
- **tkinter**: GUI framework
- **anthropic**: Claude API client
- **requests**: HTTP client for OpenWeather
- **python-dotenv**: Environment variable management

## License

Educational project for Software Engineering course.

## Contributors

University student project - Software Engineering & AI module

---

**Note**: This is a prototype system for educational purposes. Production deployment would require additional safety validations, redundancy systems, and regulatory approvals.
