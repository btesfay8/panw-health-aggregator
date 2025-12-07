import json
from datetime import datetime, timezone
from dateutil import parser, tz

def load_json(filename):
    try: 
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: the file {filename} was not found.")
        return []
    except json.JSONDecodeError:
        print(f"Error: Failed to decode JSON from {filename}.")
        return []
    

def normalize_to_utc(date_str, tz_map=None):
    #Parses a data string and converts it to UTC.
    if tz_map is None:
        tz_map = {"PST": tz.gettz("America/Los_Angeles"),
                  "PDT": tz.gettz("America/Los_Angeles")}
        
    date_time = parser.parse(date_str, tzinfos=tz_map)
    if date_time.tzinfo is None:
        date_time = date_time.replace(tzinfo=timezone.utc)
    return date_time.astimezone(timezone.utc)