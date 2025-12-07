from normalize import normalize_to_utc

def merge_data(sleep_data, workout_data):
    merged_data = {}
    for entry in sleep_data:
        dt = normalize_to_utc (entry["sleep_start"])
        date_key = dt.strftime("%Y-%m-%d")

        if date_key not in merged_data:
            merged_data[date_key] = {"sleep_hours": 0, "calories": 0, "workouts": []}

        if "hours_slept" in entry:
            merged_data[date_key]["sleep_hours"] += entry["hours_slept"]

    for entry in workout_data:
        dt = normalize_to_utc(entry["workout_time"])
        date_key = dt.strftime("%Y-%m-%d")

        if date_key not in merged_data:
            merged_data[date_key] = {"sleep_hours": 0, "calories": 0, "workouts": []}

        merged_data[date_key]["calories"] += entry.get("calories_burned", 0)
        merged_data[date_key]['workouts'].append(entry['workout_type'])


    return merged_data



    