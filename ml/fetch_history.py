import requests
import json
import pandas as pd 

#this command will fetch the weather data from the open meteo
URL= "https://archive-api.open-meteo.com/v1/archive"
PARAMS= {
     "latitude": 21.1458,
     "longitude": 79.0882,
     "start_date":"2021-01-01",
     "end_date": "2025-12-31",
     "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
     "timezone": "Asia/Kolkata"

}
response = requests.get(URL,params=PARAMS,timeout=10).json()["daily"]
#dataframe
df= pd.DataFrame(response)
df["month"]= pd.to_datetime(df["time"]).dt.month

months= ["Jan","Feb","Mar","Apr","May","Jun","July", "Aug", "Sep", "Aug","Nov","Dec"]
monthly=[]

for m in range(1,13):
    sub =df[df["month"]==m]
    monthly.append({
       "month": months[m - 1],
        "avg_temp_max": round(float(sub["temperature_2m_max"].mean()), 1),
        "avg_temp_min": round(float(sub["temperature_2m_min"].mean()), 1),
        "avg_rainfall_mm": round(float(sub["precipitation_sum"].sum() / 5), 1)
    })

with open("ml/data/cache/nagpur_history.json","w") as f:
    json.dump(monthly,f,indent=2)

    print("Saved data/nagpur_history.json")    