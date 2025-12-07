import argparse
import json
from normalize import load_json, normalize_to_utc
from merge import merge_data
from metrics import analyze_correlation

def main():
    parser = argparse.ArgumentParser(
        description="Personal Health Data Aggregator CLI"
    )
    parser.add_argument(
        "command",
        choices=["summary", "raw"],
        help="Run a summary report or inspect raw merged data."  
    )

    args = parser.parse_args()
    sleep = load_json("data/sleep.json")
    workouts = load_json("data/workouts.json")

    merged = merge_data(sleep, workouts)
    if args.command == "raw" :
        print(json.dumps(merged, indent=4))
        return
    if args.command == "summary":
       # print("\nDEBUG MERGED:", json.dumps(merged, indent=4))
        avg = analyze_correlation(merged)
        print("\n ---- Personal Health Summary Report ----")
        print(f"Average calories burned on less than 6 hours of sleep days: {avg:.2f} kcal\n")
    
if __name__ == "__main__":
    main()