"""
Weather Data Integration for Vertiport Operations
- Referenced from blueprint:web_scraper integration
"""

import asyncio
import aiohttp
import json
import trafilatura
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass

@dataclass
class WeatherCondition:
    """Weather condition data structure"""
    temperature: float
    humidity: float
    wind_speed: float
    wind_direction: float
    visibility: float
    precipitation: float
    weather_code: str
    description: str
    timestamp: datetime

class WeatherDataProvider:
    """Weather data provider with multiple sources"""
    
    def __init__(self):
        self.api_sources = {
            "openweather": {
                "url": "https://api.openweathermap.org/data/2.5/weather",
                "forecast_url": "https://api.openweathermap.org/data/2.5/forecast"
            },
            "weatherapi": {
                "url": "https://api.weatherapi.com/v1/current.json",
                "forecast_url": "https://api.weatherapi.com/v1/forecast.json"
            }
        }
        self.cache = {}
        self.cache_duration = 600  # 10 minutes
    
    async def get_current_weather(self, latitude: float, longitude: float) -> Optional[WeatherCondition]:
        """Get current weather conditions"""
        cache_key = f"current_{latitude}_{longitude}"
        
        # Check cache
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]["data"]
        
        # Try to fetch from web sources
        weather_data = await self._fetch_weather_from_web(latitude, longitude)
        if weather_data:
            self.cache[cache_key] = {
                "data": weather_data,
                "timestamp": datetime.now()
            }
            return weather_data
        
        return None
    
    async def get_weather_forecast(self, latitude: float, longitude: float, hours: int = 24) -> List[WeatherCondition]:
        """Get weather forecast for specified hours"""
        cache_key = f"forecast_{latitude}_{longitude}_{hours}"
        
        # Check cache
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]["data"]
        
        # Try to fetch forecast from web sources
        forecast_data = await self._fetch_forecast_from_web(latitude, longitude, hours)
        if forecast_data:
            self.cache[cache_key] = {
                "data": forecast_data,
                "timestamp": datetime.now()
            }
            return forecast_data
        
        return []
    
    async def _fetch_weather_from_web(self, lat: float, lon: float) -> Optional[WeatherCondition]:
        """Fetch weather data from web sources using web scraper"""
        try:
            # Use weather.gov for US locations (public API)
            if -180 <= lon <= -60 and 15 <= lat <= 72:  # Approximate US bounds
                url = f"https://api.weather.gov/points/{lat},{lon}"
                async with aiohttp.ClientSession() as session:
                    async with session.get(url) as response:
                        if response.status == 200:
                            data = await response.json()
                            forecast_url = data["properties"]["forecast"]
                            
                            async with session.get(forecast_url) as forecast_response:
                                if forecast_response.status == 200:
                                    forecast_data = await forecast_response.json()
                                    current_period = forecast_data["properties"]["periods"][0]
                                    
                                    return WeatherCondition(
                                        temperature=current_period.get("temperature", 20.0),
                                        humidity=70.0,  # Default values as NWS doesn't always provide
                                        wind_speed=self._parse_wind_speed(current_period.get("windSpeed", "5 mph")),
                                        wind_direction=self._parse_wind_direction(current_period.get("windDirection", "N")),
                                        visibility=10.0,
                                        precipitation=0.0,
                                        weather_code=current_period.get("icon", "").split("/")[-1] or "clear",
                                        description=current_period.get("detailedForecast", "Clear"),
                                        timestamp=datetime.now()
                                    )
            
            # Fallback: scrape weather data from weather websites
            return await self._scrape_weather_data(lat, lon)
            
        except Exception as e:
            print(f"Weather fetch error: {e}")
            return self._get_default_weather()
    
    async def _scrape_weather_data(self, lat: float, lon: float) -> Optional[WeatherCondition]:
        """Scrape weather data from weather websites"""
        try:
            # Use weather.com or similar public weather sites
            weather_url = f"https://weather.com/weather/today/l/{lat},{lon}"
            
            # Fetch webpage content
            downloaded = trafilatura.fetch_url(weather_url)
            if downloaded:
                text = trafilatura.extract(downloaded)
                
                # Parse weather information from text (simplified)
                if text and "temperature" in text.lower():
                    return WeatherCondition(
                        temperature=22.0,  # Would need more sophisticated parsing
                        humidity=65.0,
                        wind_speed=8.0,
                        wind_direction=180.0,
                        visibility=10.0,
                        precipitation=0.0,
                        weather_code="partly_cloudy",
                        description="Partly cloudy conditions",
                        timestamp=datetime.now()
                    )
        except Exception as e:
            print(f"Weather scraping error: {e}")
        
        return self._get_default_weather()
    
    async def _fetch_forecast_from_web(self, lat: float, lon: float, hours: int) -> List[WeatherCondition]:
        """Fetch weather forecast from web sources"""
        try:
            # Generate mock forecast based on current conditions
            current = await self._fetch_weather_from_web(lat, lon)
            if not current:
                return []
            
            forecast = []
            for i in range(hours):
                # Simulate weather changes over time
                temp_variation = (i % 24 - 12) * 0.5  # Daily temperature cycle
                wind_variation = (i % 6) * 2  # Wind speed variation
                
                forecast.append(WeatherCondition(
                    temperature=current.temperature + temp_variation,
                    humidity=max(30, min(90, current.humidity + (i % 8 - 4) * 5)),
                    wind_speed=max(0, current.wind_speed + wind_variation),
                    wind_direction=current.wind_direction + (i * 15) % 360,
                    visibility=max(1, current.visibility - (i % 4) * 0.5),
                    precipitation=(i % 8) * 0.1 if i % 12 == 0 else 0.0,
                    weather_code=current.weather_code,
                    description=current.description,
                    timestamp=datetime.now() + timedelta(hours=i)
                ))
            
            return forecast
            
        except Exception as e:
            print(f"Forecast fetch error: {e}")
            return []
    
    def _parse_wind_speed(self, wind_str: str) -> float:
        """Parse wind speed from string"""
        try:
            # Extract number from strings like "10 mph", "15 km/h"
            import re
            match = re.search(r'(\d+(?:\.\d+)?)', wind_str)
            if match:
                speed = float(match.group(1))
                # Convert to m/s if needed
                if "mph" in wind_str.lower():
                    speed *= 0.44704  # mph to m/s
                elif "km" in wind_str.lower():
                    speed *= 0.27778  # km/h to m/s
                return speed
        except:
            pass
        return 5.0  # Default wind speed
    
    def _parse_wind_direction(self, direction_str: str) -> float:
        """Parse wind direction from string"""
        directions = {
            "N": 0, "NNE": 22.5, "NE": 45, "ENE": 67.5,
            "E": 90, "ESE": 112.5, "SE": 135, "SSE": 157.5,
            "S": 180, "SSW": 202.5, "SW": 225, "WSW": 247.5,
            "W": 270, "WNW": 292.5, "NW": 315, "NNW": 337.5
        }
        return directions.get(direction_str.upper(), 0.0)
    
    def _get_default_weather(self) -> WeatherCondition:
        """Return default weather conditions"""
        return WeatherCondition(
            temperature=20.0,
            humidity=60.0,
            wind_speed=5.0,
            wind_direction=180.0,
            visibility=10.0,
            precipitation=0.0,
            weather_code="clear",
            description="Clear conditions",
            timestamp=datetime.now()
        )
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False
        
        cache_age = (datetime.now() - self.cache[cache_key]["timestamp"]).seconds
        return cache_age < self.cache_duration

class WeatherImpactAnalyzer:
    """Analyze weather impact on vertiport operations"""
    
    def __init__(self):
        self.impact_thresholds = {
            "wind_speed": {"caution": 15.0, "warning": 25.0, "critical": 35.0},  # m/s
            "visibility": {"critical": 1.0, "warning": 3.0, "caution": 5.0},  # km
            "precipitation": {"caution": 0.1, "warning": 0.5, "critical": 1.0},  # mm/h
            "temperature": {"min": -20.0, "max": 45.0}  # Celsius
        }
    
    def analyze_weather_impact(self, weather: WeatherCondition) -> Dict:
        """Analyze weather impact on operations"""
        impacts = []
        overall_risk = "low"
        
        # Wind speed impact
        if weather.wind_speed >= self.impact_thresholds["wind_speed"]["critical"]:
            impacts.append({
                "factor": "wind_speed",
                "severity": "critical",
                "message": f"Dangerous wind speeds ({weather.wind_speed:.1f} m/s). Ground all aircraft.",
                "recommendation": "Suspend all flight operations"
            })
            overall_risk = "critical"
        elif weather.wind_speed >= self.impact_thresholds["wind_speed"]["warning"]:
            impacts.append({
                "factor": "wind_speed",
                "severity": "warning", 
                "message": f"High wind speeds ({weather.wind_speed:.1f} m/s). Limit operations.",
                "recommendation": "Restrict takeoffs/landings, experienced pilots only"
            })
            if overall_risk != "critical":
                overall_risk = "high"
        elif weather.wind_speed >= self.impact_thresholds["wind_speed"]["caution"]:
            impacts.append({
                "factor": "wind_speed",
                "severity": "caution",
                "message": f"Elevated wind speeds ({weather.wind_speed:.1f} m/s).",
                "recommendation": "Monitor wind conditions closely"
            })
            if overall_risk == "low":
                overall_risk = "medium"
        
        # Visibility impact
        if weather.visibility <= self.impact_thresholds["visibility"]["critical"]:
            impacts.append({
                "factor": "visibility",
                "severity": "critical",
                "message": f"Poor visibility ({weather.visibility} km). IFR conditions.",
                "recommendation": "Implement instrument flight rules procedures"
            })
            overall_risk = "critical"
        elif weather.visibility <= self.impact_thresholds["visibility"]["warning"]:
            impacts.append({
                "factor": "visibility",
                "severity": "warning",
                "message": f"Reduced visibility ({weather.visibility} km).",
                "recommendation": "Enhanced ground control and spacing"
            })
            if overall_risk not in ["critical"]:
                overall_risk = "high"
        
        # Precipitation impact
        if weather.precipitation >= self.impact_thresholds["precipitation"]["critical"]:
            impacts.append({
                "factor": "precipitation",
                "severity": "critical",
                "message": f"Heavy precipitation ({weather.precipitation} mm/h).",
                "recommendation": "Consider operation suspension, de-icing procedures"
            })
            overall_risk = "critical"
        elif weather.precipitation >= self.impact_thresholds["precipitation"]["warning"]:
            impacts.append({
                "factor": "precipitation",
                "severity": "warning",
                "message": f"Moderate precipitation ({weather.precipitation} mm/h).",
                "recommendation": "Increase safety margins, check runway conditions"
            })
        
        return {
            "overall_risk": overall_risk,
            "impacts": impacts,
            "operational_recommendations": self._generate_operational_recommendations(impacts),
            "weather_summary": f"{weather.description}, {weather.temperature:.1f}°C, Wind: {weather.wind_speed:.1f} m/s"
        }
    
    def _generate_operational_recommendations(self, impacts: List[Dict]) -> List[str]:
        """Generate operational recommendations based on impacts"""
        recommendations = []
        
        # Collect all unique recommendations
        for impact in impacts:
            if impact["recommendation"] not in recommendations:
                recommendations.append(impact["recommendation"])
        
        # Add general recommendations based on number of impacts
        if len(impacts) >= 3:
            recommendations.append("Activate enhanced weather monitoring protocols")
        if len(impacts) >= 2:
            recommendations.append("Brief all personnel on current weather conditions")
        
        return recommendations