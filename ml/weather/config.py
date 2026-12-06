from pathlib import Path

# Open Meteo
forecast_url="https://api.open-meteo.com/v1/forecast"
archive_url= "https://archive-api.open-meteo.com/v1/archive"
timezone = "Asia/Kolkata"

#History

HISTORY_YEARS =15
HISTORY_LAG_DAYS= 7

FORECAST_CACHE_HOURS=3
FORECAST_CACHE_HOURS_HISTORY = 30*24

REQUEST_TIMEOUTS=10
RETRY_WAITS= (1,2,4)
