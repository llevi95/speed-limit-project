"""
Air Quality Checker with LLM Decision Making
Simple module for checking air quality and getting LLM recommendations
"""
import os
import json
import requests
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Austria coordinates (Vienna as default location)
AUSTRIA_LAT = 48.2082
AUSTRIA_LON = 16.3738

class AirQualityChecker:
    """
    Handles air quality API calls and LLM-based speed limit decisions.

    Features beginner-friendly test mode that works without API keys!
    """

    def __init__(self, test_mode=True):
        """
        Initialize the checker.

        Args:
            test_mode: If True, uses mock data instead of real APIs (no keys needed)
        """
        self.test_mode = test_mode

        if not test_mode:
            # Load API keys from environment variables
            self.openweather_key = os.getenv('OPENWEATHER_API_KEY')
            self.anthropic_key = os.getenv('ANTHROPIC_API_KEY')

            # Initialize Anthropic client
            if self.anthropic_key:
                self.anthropic = Anthropic(api_key=self.anthropic_key)
            else:
                self.anthropic = None

    def get_air_quality(self):
        """
        Fetch current air quality data for Austria.

        Returns:
            dict: Air quality data with AQI and pollutant levels
        """
        if self.test_mode:
            # Mock data for testing without API keys
            return {
                'aqi': 3,  # AQI scale: 1=Good, 2=Fair, 3=Moderate, 4=Poor, 5=Very Poor
                'pm2_5': 25.5,  # Fine particulate matter (μg/m³)
                'pm10': 35.2,   # Coarse particulate matter (μg/m³)
                'no2': 45.8,    # Nitrogen dioxide (μg/m³)
                'o3': 62.1,     # Ozone (μg/m³)
                'location': 'Vienna, Austria (TEST MODE)'
            }

        # Real API call to OpenWeather
        if not self.openweather_key:
            raise ValueError("OPENWEATHER_API_KEY not found. Set it in .env file or use test_mode=True")

        try:
            url = f"http://api.openweathermap.org/data/2.5/air_pollution"
            params = {
                'lat': AUSTRIA_LAT,
                'lon': AUSTRIA_LON,
                'appid': self.openweather_key
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Extract relevant data
            aqi_data = data['list'][0]
            components = aqi_data['components']

            return {
                'aqi': aqi_data['main']['aqi'],
                'pm2_5': components.get('pm2_5', 0),
                'pm10': components.get('pm10', 0),
                'no2': components.get('no2', 0),
                'o3': components.get('o3', 0),
                'location': 'Vienna, Austria'
            }

        except requests.exceptions.RequestException as e:
            print(f"Error fetching air quality data: {e}")
            # Fallback to test data if API fails
            return self.get_air_quality_from_test_mode()

    def get_air_quality_from_test_mode(self):
        """Fallback method that returns test data"""
        original_mode = self.test_mode
        self.test_mode = True
        data = self.get_air_quality()
        self.test_mode = original_mode
        return data

    def ask_llm_for_decision(self, air_quality_data, current_speed_limit):
        """
        Ask Claude LLM to decide if speed limit should be reduced based on air quality.

        Args:
            air_quality_data: dict with air quality metrics
            current_speed_limit: int, the current speed limit before air quality consideration

        Returns:
            dict: {
                'should_reduce': bool,
                'new_speed_limit': int,
                'reduction_amount': int,
                'reasoning': str
            }
        """
        if self.test_mode:
            # Mock LLM decision for testing
            # Moderate air quality (AQI=3) -> small reduction
            if air_quality_data['aqi'] >= 4:
                return {
                    'should_reduce': True,
                    'new_speed_limit': max(40, current_speed_limit - 20),
                    'reduction_amount': 20,
                    'reasoning': '[TEST MODE] Poor air quality detected. Reducing speed to minimize emissions and improve safety.'
                }
            elif air_quality_data['aqi'] == 3:
                return {
                    'should_reduce': True,
                    'new_speed_limit': max(60, current_speed_limit - 10),
                    'reduction_amount': 10,
                    'reasoning': '[TEST MODE] Moderate air quality. Small reduction recommended to help reduce pollution.'
                }
            else:
                return {
                    'should_reduce': False,
                    'new_speed_limit': current_speed_limit,
                    'reduction_amount': 0,
                    'reasoning': '[TEST MODE] Air quality is good. No speed reduction needed.'
                }

        # Real LLM call
        if not self.anthropic:
            raise ValueError("ANTHROPIC_API_KEY not found. Set it in .env file or use test_mode=True")

        try:
            # System prompt with decision rules (cached for consistency and performance)
            system_prompt = """You are a traffic safety expert analyzing air quality data to determine if highway speed limits should be reduced.

DECISION RULES (follow these strictly):
1. AQI 5 (Very Poor): Reduce speed by 30 km/h (minimum 40 km/h)
2. AQI 4 (Poor): Reduce speed by 20 km/h (minimum 50 km/h)
3. AQI 3 (Moderate): Reduce speed by 10 km/h (minimum 60 km/h)
4. AQI 1-2 (Good/Fair): No reduction needed

ADDITIONAL CONSIDERATIONS:
- If PM2.5 > 50 μg/m³ OR PM10 > 100 μg/m³, consider one level higher reduction
- Speed limits must be one of: 40, 50, 60, 70, 80 km/h
- Reducing speed reduces vehicle emissions and improves air quality

OUTPUT FORMAT:
Respond ONLY with valid JSON in this exact structure:
{
  "should_reduce": true or false,
  "new_speed_limit": 40-80,
  "reasoning": "one sentence explanation"
}"""

            # User prompt with current data
            user_prompt = f"""Current air quality data for Vienna, Austria:
- Air Quality Index (AQI): {air_quality_data['aqi']} (scale: 1=Good, 2=Fair, 3=Moderate, 4=Poor, 5=Very Poor)
- PM2.5 (fine particles): {air_quality_data['pm2_5']} μg/m³
- PM10 (coarse particles): {air_quality_data['pm10']} μg/m³
- NO2 (nitrogen dioxide): {air_quality_data['no2']} μg/m³
- O3 (ozone): {air_quality_data['o3']} μg/m³

Current speed limit (before air quality adjustment): {current_speed_limit} km/h

Based on the decision rules, what should the new speed limit be?"""

            # Call Claude API with prompt caching and temperature=0
            message = self.anthropic.messages.create(
                model="claude-3-haiku-20240307",  # Using Haiku (available on free tier)
                max_tokens=300,
                temperature=0,  # Set to 0 for fully deterministic responses
                system=[
                    {
                        "type": "text",
                        "text": system_prompt,
                        "cache_control": {"type": "ephemeral"}  # Cache the system prompt
                    }
                ],
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )

            # Parse LLM response
            # Extract text content from the message
            response_text = ""
            for block in message.content:
                if hasattr(block, 'text'):
                    response_text = block.text
                    break

            return self._parse_llm_response(response_text, current_speed_limit)

        except Exception as e:
            print(f"Error calling LLM: {e}")
            # Fallback to rule-based decision if LLM fails
            return self._fallback_decision(air_quality_data, current_speed_limit)

    def _parse_llm_response(self, response_text, current_speed_limit):
        """Parse the LLM's JSON response"""
        try:
            # Try to extract JSON from the response (in case LLM adds extra text)
            # Find JSON object in the response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1

            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                data = json.loads(json_str)

                should_reduce = data.get('should_reduce', False)
                new_speed_limit = data.get('new_speed_limit', current_speed_limit)
                reasoning = data.get('reasoning', 'LLM decision')

                # Ensure speed limit is valid
                valid_speeds = [40, 50, 60, 70, 80]
                if new_speed_limit not in valid_speeds:
                    # Round to nearest valid speed
                    new_speed_limit = min(valid_speeds, key=lambda x: abs(x - new_speed_limit))

                reduction_amount = max(0, current_speed_limit - new_speed_limit)

                return {
                    'should_reduce': should_reduce,
                    'new_speed_limit': new_speed_limit,
                    'reduction_amount': reduction_amount,
                    'reasoning': reasoning
                }
            else:
                raise ValueError("No JSON found in response")

        except Exception as e:
            print(f"Error parsing LLM response: {e}")
            print(f"Response was: {response_text}")
            # Return safe default
            return {
                'should_reduce': False,
                'new_speed_limit': current_speed_limit,
                'reduction_amount': 0,
                'reasoning': f'Failed to parse LLM response: {str(e)}'
            }

    def _fallback_decision(self, air_quality_data, current_speed_limit):
        """Simple rule-based fallback if LLM fails"""
        aqi = air_quality_data['aqi']

        if aqi >= 5:  # Very Poor
            new_speed = max(40, current_speed_limit - 30)
            return {
                'should_reduce': True,
                'new_speed_limit': new_speed,
                'reduction_amount': current_speed_limit - new_speed,
                'reasoning': 'Very poor air quality (rule-based fallback)'
            }
        elif aqi >= 4:  # Poor
            new_speed = max(50, current_speed_limit - 20)
            return {
                'should_reduce': True,
                'new_speed_limit': new_speed,
                'reduction_amount': current_speed_limit - new_speed,
                'reasoning': 'Poor air quality (rule-based fallback)'
            }
        elif aqi >= 3:  # Moderate
            new_speed = max(60, current_speed_limit - 10)
            return {
                'should_reduce': True,
                'new_speed_limit': new_speed,
                'reduction_amount': current_speed_limit - new_speed,
                'reasoning': 'Moderate air quality (rule-based fallback)'
            }
        else:  # Good or Fair
            return {
                'should_reduce': False,
                'new_speed_limit': current_speed_limit,
                'reduction_amount': 0,
                'reasoning': 'Good air quality (rule-based fallback)'
            }

    def check_and_adjust_speed_limit(self, current_speed_limit):
        """
        Main method: Get air quality and LLM decision in one call.

        Args:
            current_speed_limit: The speed limit before air quality consideration

        Returns:
            dict: {
                'air_quality': dict with AQI data,
                'decision': dict with speed limit decision,
                'final_speed_limit': int
            }
        """
        # Get air quality data
        air_quality = self.get_air_quality()

        # Get LLM decision
        decision = self.ask_llm_for_decision(air_quality, current_speed_limit)

        return {
            'air_quality': air_quality,
            'decision': decision,
            'final_speed_limit': decision['new_speed_limit']
        }


# Simple test function
if __name__ == "__main__":
    print("Testing Air Quality Checker (Test Mode - No API Keys Needed)\n")

    # Test with mock data
    checker = AirQualityChecker(test_mode=True)

    test_speed_limits = [80, 70, 60]

    for speed in test_speed_limits:
        print(f"\n--- Testing with current speed limit: {speed} km/h ---")
        result = checker.check_and_adjust_speed_limit(speed)

        print(f"Air Quality (AQI): {result['air_quality']['aqi']}")
        print(f"PM2.5: {result['air_quality']['pm2_5']} μg/m³")
        print(f"Decision: {'REDUCE' if result['decision']['should_reduce'] else 'NO CHANGE'}")
        print(f"New Speed Limit: {result['final_speed_limit']} km/h")
        print(f"Reasoning: {result['decision']['reasoning']}")
