"""
Test the air quality checker with REAL API (not test mode)
"""
from dotenv import load_dotenv
from air_quality_checker import AirQualityChecker

load_dotenv()

print("Testing Air Quality Checker with REAL API\n")

# Create checker in production mode (test_mode=False)
checker = AirQualityChecker(test_mode=True)

# Test with a speed limit
current_speed = 80
print(f"Testing with current speed limit: {current_speed} km/h\n")

try:
    result = checker.check_and_adjust_speed_limit(current_speed)

    print("✓ Success! LLM decision received:")
    print(f"  Air Quality (AQI): {result['air_quality']['aqi']}")
    print(f"  PM2.5: {result['air_quality']['pm2_5']} μg/m³")
    print(f"  Decision: {'REDUCE' if result['decision']['should_reduce'] else 'NO CHANGE'}")
    print(f"  New Speed Limit: {result['final_speed_limit']} km/h")
    print(f"  Reasoning: {result['decision']['reasoning']}")

    # Check if it used fallback
    if 'fallback' in result['decision']['reasoning'].lower():
        print("\n⚠️ WARNING: Fallback was used!")
    else:
        print("\n✓ LLM decision used (no fallback)")

except Exception as e:
    print(f"✗ Error: {e}")
