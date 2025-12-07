def analyze_correlation(merged_data, threshold=6):
    vals = []
    for date, stats in merged_data.items():
        if 0 < stats["sleep_hours"] < threshold:
            vals.append(stats["calories"])
    
    if not vals:
        return 0
    return sum (vals) / len(vals)