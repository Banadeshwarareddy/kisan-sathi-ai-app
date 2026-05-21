"""
Weather Service Layer
Handles all weather API interactions with caching and error handling
"""
import requests
from django.core.cache import cache
from django.conf import settings
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class WeatherService:
    """
    Professional Weather API Service with caching and error handling
    Supports OpenWeatherMap API
    """
    
    BASE_URL = "https://api.openweathermap.org/data/2.5"
    GEO_URL = "https://api.openweathermap.org/geo/1.0"
    
    def __init__(self):
        self.api_key = settings.OPENWEATHERMAP_API_KEY
        if not self.api_key:
            logger.warning("OpenWeatherMap API key not configured in settings")
        else:
            logger.info(f"Weather API initialized with key: {self.api_key[:8]}...")
    
    def get_current_weather(self, city=None, lat=None, lon=None):
        """
        Get current weather data with caching
        Args:
            city: City name (e.g., "Indore,IN")
            lat: Latitude
            lon: Longitude
        Returns:
            dict: Weather data or None
        """
        if not self.api_key:
            logger.warning("No API key - returning demo weather")
            return self._get_demo_weather()
        
        # Create cache key
        cache_key = f"weather_current_{city or f'{lat},{lon}'}"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            logger.info(f"Returning cached weather for {cache_key}")
            return cached_data
        
        try:
            params = {
                'appid': self.api_key,
                'units': 'metric'
            }
            
            if city:
                params['q'] = city
            elif lat and lon:
                params['lat'] = lat
                params['lon'] = lon
            else:
                return self._get_demo_weather()
            
            logger.info(f"Fetching weather from API for: {city or f'{lat},{lon}'}")
            
            response = requests.get(
                f"{self.BASE_URL}/weather",
                params=params,
                timeout=10
            )
            
            logger.info(f"API Response Status: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"API Error: {response.status_code} - {response.text}")
                return self._get_demo_weather()
            
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully fetched weather for: {data.get('name')}")
            
            weather_data = self._format_current_weather(data)
            
            # Cache for 10 minutes
            cache.set(cache_key, weather_data, 600)
            
            return weather_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Weather API error: {str(e)}")
            return self._get_demo_weather()
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return self._get_demo_weather()
    
    def get_forecast(self, city=None, lat=None, lon=None):
        """
        Get 7-day weather forecast with caching
        """
        if not self.api_key:
            logger.warning("No API key - returning demo forecast")
            return self._get_demo_forecast()
        
        cache_key = f"weather_forecast_{city or f'{lat},{lon}'}"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            logger.info(f"Returning cached forecast for {cache_key}")
            return cached_data
        
        try:
            params = {
                'appid': self.api_key,
                'units': 'metric'
            }
            
            if city:
                params['q'] = city
            elif lat and lon:
                params['lat'] = lat
                params['lon'] = lon
            else:
                return self._get_demo_forecast()
            
            logger.info(f"Fetching forecast from API for: {city or f'{lat},{lon}'}")
            
            # Try 5-day/3-hour forecast (available in free plan)
            response = requests.get(
                f"{self.BASE_URL}/forecast",
                params=params,
                timeout=10
            )
            
            logger.info(f"Forecast API Response Status: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"Forecast API Error: {response.status_code} - {response.text}")
                return self._get_demo_forecast()
            
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"Successfully fetched forecast")
            
            forecast_data = self._format_forecast(data)
            
            # Cache for 30 minutes
            cache.set(cache_key, forecast_data, 1800)
            
            return forecast_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Forecast API error: {str(e)}")
            return self._get_demo_forecast()
        except Exception as e:
            logger.error(f"Unexpected forecast error: {str(e)}")
            return self._get_demo_forecast()
    
    def search_cities(self, query):
        """
        Search for cities by name
        """
        if not self.api_key:
            logger.warning("No API key for city search")
            return []
            
        if len(query) < 2:
            return []
        
        try:
            params = {
                'q': query,
                'limit': 5,
                'appid': self.api_key
            }
            
            logger.info(f"Searching cities for: {query}")
            
            response = requests.get(
                f"{self.GEO_URL}/direct",
                params=params,
                timeout=5
            )
            
            logger.info(f"City search response: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"City search error: {response.status_code}")
                return []
            
            response.raise_for_status()
            
            cities = response.json()
            logger.info(f"Found {len(cities)} cities")
            
            return [
                {
                    'name': city.get('name'),
                    'country': city.get('country'),
                    'state': city.get('state', ''),
                    'lat': city.get('lat'),
                    'lon': city.get('lon'),
                    'display': f"{city.get('name')}, {city.get('state', '')} {city.get('country')}".strip(', ')
                }
                for city in cities
            ]
            
        except requests.exceptions.RequestException as e:
            logger.error(f"City search error: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected city search error: {str(e)}")
            return []
    
    def _format_current_weather(self, data):
        """Format API response to standardized structure"""
        return {
            'city': data.get('name'),
            'country': data.get('sys', {}).get('country'),
            'temperature': round(data.get('main', {}).get('temp', 0)),
            'feels_like': round(data.get('main', {}).get('feels_like', 0)),
            'temp_min': round(data.get('main', {}).get('temp_min', 0)),
            'temp_max': round(data.get('main', {}).get('temp_max', 0)),
            'humidity': data.get('main', {}).get('humidity', 0),
            'pressure': data.get('main', {}).get('pressure', 0),
            'wind_speed': round(data.get('wind', {}).get('speed', 0) * 3.6, 1),  # m/s to km/h
            'wind_deg': data.get('wind', {}).get('deg', 0),
            'clouds': data.get('clouds', {}).get('all', 0),
            'visibility': data.get('visibility', 0) // 1000,  # meters to km
            'description': data.get('weather', [{}])[0].get('description', '').title(),
            'icon': data.get('weather', [{}])[0].get('icon', '01d'),
            'main': data.get('weather', [{}])[0].get('main', 'Clear'),
            'sunrise': datetime.fromtimestamp(data.get('sys', {}).get('sunrise', 0)).strftime('%H:%M'),
            'sunset': datetime.fromtimestamp(data.get('sys', {}).get('sunset', 0)).strftime('%H:%M'),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'lat': data.get('coord', {}).get('lat'),
            'lon': data.get('coord', {}).get('lon'),
        }
    
    def _format_forecast(self, data):
        """Format forecast data"""
        forecast_list = []
        
        if 'list' in data:
            # Group by day for 5-day/3-hour forecast
            daily_data = {}
            for item in data['list']:
                date = datetime.fromtimestamp(item['dt']).date()
                if date not in daily_data:
                    daily_data[date] = {
                        'temps': [],
                        'conditions': [],
                        'icons': []
                    }
                daily_data[date]['temps'].append(item['main']['temp'])
                daily_data[date]['conditions'].append(item['weather'][0]['main'])
                daily_data[date]['icons'].append(item['weather'][0]['icon'])
            
            for date, values in list(daily_data.items())[:7]:
                forecast_list.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day': date.strftime('%a'),
                    'temp_min': round(min(values['temps'])),
                    'temp_max': round(max(values['temps'])),
                    'condition': max(set(values['conditions']), key=values['conditions'].count),
                    'icon': max(set(values['icons']), key=values['icons'].count),
                })
        
        return forecast_list[:7]
    
    def _get_demo_weather(self):
        """Return demo weather data when API is not configured"""
        return {
            'city': 'Indore',
            'country': 'IN',
            'temperature': 28,
            'feels_like': 30,
            'temp_min': 24,
            'temp_max': 32,
            'humidity': 65,
            'pressure': 1013,
            'wind_speed': 12.5,
            'wind_deg': 180,
            'clouds': 40,
            'visibility': 10,
            'description': 'Partly Cloudy',
            'icon': '02d',
            'main': 'Clouds',
            'sunrise': '06:15',
            'sunset': '18:45',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'lat': 22.7196,
            'lon': 75.8577,
            'demo': True
        }
    
    def _get_demo_forecast(self):
        """Return demo forecast data"""
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        icons = ['01d', '02d', '03d', '10d', '01d', '02d', '01d']
        temps_max = [32, 30, 28, 26, 31, 33, 34]
        temps_min = [24, 22, 20, 18, 23, 25, 26]
        
        forecast = []
        for i in range(7):
            date = datetime.now() + timedelta(days=i)
            forecast.append({
                'date': date.strftime('%Y-%m-%d'),
                'day': days[i],
                'temp_min': temps_min[i],
                'temp_max': temps_max[i],
                'condition': 'Sunny' if i % 2 == 0 else 'Cloudy',
                'icon': icons[i],
            })
        
        return forecast

    def get_farming_recommendations(self, weather_data):
        """
        Generate farming recommendations based on weather
        """
        temp = weather_data.get('temperature', 0)
        humidity = weather_data.get('humidity', 0)
        wind_speed = weather_data.get('wind_speed', 0)
        condition = weather_data.get('main', '')
        
        recommendations = []
        
        # Temperature-based recommendations
        if temp > 35:
            recommendations.append({
                'type': 'warning',
                'icon': 'warning',
                'title': 'High Temperature Alert',
                'message': 'Increase irrigation frequency. Provide shade for sensitive crops.'
            })
        elif temp < 10:
            recommendations.append({
                'type': 'warning',
                'icon': 'ac_unit',
                'title': 'Cold Weather Alert',
                'message': 'Protect crops from frost. Consider covering sensitive plants.'
            })
        
        # Rain-based recommendations
        if 'Rain' in condition:
            recommendations.append({
                'type': 'info',
                'icon': 'umbrella',
                'title': 'Rain Expected',
                'message': 'Postpone irrigation. Good time for transplanting.'
            })
        
        # Humidity recommendations
        if humidity > 80:
            recommendations.append({
                'type': 'caution',
                'icon': 'water_drop',
                'title': 'High Humidity',
                'message': 'Monitor for fungal diseases. Ensure good air circulation.'
            })
        
        # Wind recommendations
        if wind_speed > 30:
            recommendations.append({
                'type': 'warning',
                'icon': 'air',
                'title': 'Strong Winds',
                'message': 'Secure loose structures. Delay pesticide spraying.'
            })
        
        # Good weather recommendation
        if 20 <= temp <= 30 and humidity < 70 and 'Clear' in condition:
            recommendations.append({
                'type': 'success',
                'icon': 'check_circle',
                'title': 'Ideal Farming Conditions',
                'message': 'Perfect weather for field operations and spraying.'
            })
        
        return recommendations
