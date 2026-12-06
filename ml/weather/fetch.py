import json
from pathlib import Path
from datetime import date, timedelta
import logging
import requests
import config
#this function will create a file while calling the API and stores the data in cache folder.
#This help at low connectivity


def _cache_path(forecast,lat,lon):
     CACHE= Path("ml\data\cache")
     return CACHE/f"{forecast}_{lat:.2f}_{lon:.2f}.json"



#this function reads the json file just created in cache , if the file doesn't exist it return NONE
def _read_cache(path,max_age_hours=None):

    if not path.exist():
        return None
    if max_age_hours == None:
        return None
            
