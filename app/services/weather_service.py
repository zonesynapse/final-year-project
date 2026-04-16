import requests
from datetime import datetime

class WeatherService:
    @staticmethod
    def get_weather_context(lat, lng):
        """
        Fetches real-time weather data for a given location using Open-Meteo API.
        Returns a dictionary with 'condition', 'code', and 'severity'.
        """
        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lng}&current=weather_code"
            # Fast timeout to not block UI if API is slow
            response = requests.get(url, timeout=3.0)
            response.raise_for_status()
            data = response.json()
            code = data.get('current', {}).get('weather_code', 0)
            
            # Map WMO weather codes to condition and severity
            # 0: Clear
            # 1, 2, 3: Cloudy
            # 45, 48: Fog
            # 51, 53, 55: Drizzle
            # 61, 63, 65, 80, 81, 82: Rain
            # 71, 73, 75, 77, 85, 86: Snow
            # 95, 96, 99: Thunderstorm
            
            condition = 'Clear'
            severity = 0.0
            
            if code in [45, 48]:
                condition = 'Fog'
                severity = 0.6
            elif code in [51, 53, 55]:
                condition = 'Light Rain'
                severity = 0.3
            elif code in [61, 63, 65, 80, 81, 82]:
                condition = 'Rain'
                severity = 0.5
            elif code in [71, 73, 75, 77, 85, 86]:
                condition = 'Snow'
                severity = 0.7
            elif code in [95, 96, 99]:
                condition = 'Thunderstorm'
                severity = 0.9
            elif code in [1]:
                condition = 'Clear'
                severity = 0.0
            elif code in [2]:
                condition = 'Partly Cloudy'
                severity = 0.05
            elif code in [3]:
                condition = 'Cloudy'
                severity = 0.1
                
        except (requests.RequestException, ValueError, KeyError):
            # Fallback if API fails
            condition = 'Clear'
            severity = 0.0
            
        chosen = {
            'condition': condition,
            'severity': severity
        }
        
        current_hour = datetime.now().hour
        is_night = current_hour < 6 or current_hour > 18
        
        if is_night:
             # Increase baseline risk for night
             chosen['severity'] += 0.2
             chosen['is_night'] = True
             if condition == 'Clear':
                 chosen['condition'] = 'Night/Clear'
        else:
             chosen['is_night'] = False
             
        # Cap severity at 1.0
        chosen['severity'] = min(chosen['severity'], 1.0)
        
        return chosen
