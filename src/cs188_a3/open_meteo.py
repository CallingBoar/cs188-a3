# sources: https://open-meteo.com/en/docs https://pypi.org/project/openmeteo-requests/

import openmeteo_requests
import requests_cache
from retry_requests import retry


def get_weather(latitude, longitude):

    # Setup the Open-Meteo API client with cache and retry on error
    cache_session = requests_cache.CachedSession('.cache', expire_after = 3600)
    retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2)
    openmeteo = openmeteo_requests.Client(session = retry_session)

    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": float(latitude),
        "longitude": float(longitude),
        "current": ["temperature_2m", "precipitation", "wind_speed_10m"]
    }
    responses = openmeteo.weather_api(url, params = params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]
    response_message = {}
    response_message['latitude'] = response.Latitude()
    response_message['longitude'] = response.Longitude()
    response_message['elevation'] = response.Elevation()
    response_message['timezone difference'] = response.UtcOffsetSeconds()

    # Process current data. The order of variables needs to be the same as requested.
    current = response.Current()
    current_temperature_2m = current.Variables(0).Value()
    current_precipitation_2m = current.Variables(1).Value()
    current_wind_speed_10m = current.Variables(2).Value()


    response_message['current time'] = current.Time()
    response_message['current temperature'] = current_temperature_2m
    response_message['current precipitation'] = current_precipitation_2m
    response_message['current wind speed'] = current_wind_speed_10m
    return response_message
