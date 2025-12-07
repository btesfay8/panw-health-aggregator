# Personal Health Data Aggregator (CLI)

This command-line tool aggregates fragmented health data from two different sources:

- **Sleep data** in **UTC**
- **Workout data** in local time (**PST**)

It normalizes all timestamps to **UTC**, merges the datasets by day, and computes how calories burned relate to days with fewer hours of sleep.

---

## Project Overview

This project is a lightweight personal health data aggregator that brings together sleep data (logged in UTC) and workout data (logged in local time). The goal is simple: take two datasets that don’t naturally align and build a pipeline that normalizes timestamps, merges the records by day, and computes a clear, meaningful metric.

What makes this project interesting is how messy real-world time data can be. Sleep logs use UTC, workouts come in PST/PDT, timestamps cross day boundaries, and formats aren’t always consistent. I wanted to build something that handles all of that cleanly and predictably without relying on manual, error-prone time math.

To keep the design modular and easy to test, the project is structured across three focused modules:

- **`normalize.py`**: parses timestamps and converts everything to UTC

- **`merge.py`**: combines sleep and workout data by UTC day

- **`metrics.py`**: calculates the average calories burned on days with low sleep

I intentionally used reliable libraries like dateutil and Python’s datetime instead of reinventing timezone logic, especially because of Daylight Saving Time and ambiguous timezone abbreviations. The final aggregated dataset makes it easy to explore patterns like whether low sleep correlates with lower activity.

---

## Methodology & Design Choices

### 1. **Timezone Normalization Strategy**

**Problem:**  
Sleep data is already in UTC, while workout data is logged in PST. A workout at **11:30 PM PST** may actually fall on the **next day in UTC**, which can cause subtle bugs when you try to compare “daily” behavior.

**My approach:**

- Normalize **all** timestamps to **UTC immediately when loaded**.
- Avoid manual offset logic (like “subtract 8 hours”) because it’s brittle and doesn’t scale well to things like daylight savings or different timezones.

### 2. **Why `python-dateutil` Instead of Only `datetime`**

The workout dataset includes timezone abbreviations like `"PST"`, which the standard `datetime` parser doesn’t reliably understand.
- `python-dateutil` lets me:
  - Parse strings like `"2023-10-01 23:30:00 PST"`
  - Map `"PST"` / `"PDT"` to a real IANA zone such as `"America/Los_Angeles"`
- I still use `datetime` for:
  - Final conversion to **UTC**
  - Formatting day keys like `"YYYY-MM-DD"`

So the split is:

- **`dateutil`** → figure out what this timestamp means
- **`datetime`** → standardize and extract the correct day

---

## Modular Architecture

To keep things maintainable and testable, I separated the logic into focused modules:

- **`normalize.py`**  
  Handles all the “messy” work of parsing and converting timestamps into UTC.

- **`merge.py`**  
  Merges sleep and workout records into a single dictionary keyed by UTC day.  
  Each day stores:
  - total `sleep_hours`
  - total `calories`
  - list of `workouts`

- **`metrics.py`**  
  Contains calculation logic for metrics, such as:
  - **Average calories burned on days with < 6 hours of sleep**

- **`cli.py`**  
  The entry point for the command-line interface.  
  It:
  - parses user commands (`summary`, `raw`)
  - loads JSON from `data/`
  - calls `normalize`, `merge`, and `metrics`
  - prints final results to the console

This separation makes it easy to test each part and swap in new metrics or inputs later without rewriting everything.

---

## Edge Cases & Verification

One of the key edge cases I tested was the **“day boundary”** issue caused by timezones.

**Example test scenario:**

- A workout happens at:  
  `2023-10-01 23:30:00 PST`
- In UTC, that is:  
  `2023-10-02T06:30:00Z`

**Expected behavior:**

- The calories for that workout should count toward **October 2nd (UTC)**, not October 1st.

**Observed result:**

- In the merged data, the workout calories are correctly attributed to **`2023-10-02`**.

This confirms that the timezone normalization and day-key logic behave as intended under cross-day scenarios.

I also tested:

- days with **sleep but no workouts**
- days with **workouts but no sleep logged**
- multiple sleep events on the same day (hours are summed)
- days with low sleep but **0 calories** (they still count toward the average calculation)

---
##   Libraries Used

This project keeps dependencies **minimal and intentional**.  
The focus is correctness, clarity, and reliable timestamp handling.

#### Python Standard Library

 **`json`**
Used to:
- Load and parse input datasets (sleep.json, workouts.json)
- Produce debug-friendly output

 **`datetime`**
Used for:
- Working with timezone-aware datetimes  
- Converting parsed timestamps into **UTC**  
- Formatting normalized dates into `YYYY-MM-DD` keys  

 **`argparse`**
Used to:
- Build the CLI interface, enabling commands like:

```bash
python3 cli.py summary
python3 cli.py raw
```
#### External Library

 **`python-dateutil`** 
Used to:
- Parse timestamps with inconsistent formats.
- Correctly interpret timezone abbreviations like PST/PDT.
- Map those abbreviations to real IANA timezones, ensuring my normalization logic correctly handles Daylight Savings Time.

---

## Testing Strategy

A comprehensive testing strategy ensures this project behaves correctly across varied real world scenarios especially those involving timezone normalization, day-boundary logic, and data merging. All tests are implemented using pytest and are organized by module for clarity and maintainability.

 **`1. Normalization Tests (test_normalize.py)`**


These tests validate that all timestamps, regardless of format or timezone, are correctly converted into UTC-aware datetime objects.

What is tested:

- PST/PDT → UTC conversion
- Ensures correct handling of U.S. daylight savings rules.
    Example: A workout at 2023-10-01 23:30:00 PST correctly converts to UTC.

- UTC (Zulu) timestamps remain unchanged

- Timestamps with no timezone default to UTC

- Multiple timestamp formats parse successfully
    (e.g., ISO-8601, space-separated, UTC suffix variations)

- Invalid timestamps raise appropriate exceptions

These tests ensure robust and reliable timezone handling, which are critical for real world health and activity datasets.


**`2. Merging Tests (test_merge.py)`**

These tests verify correct aggregation of sleep and workout data by UTC day, ensuring no off-by-one errors across day boundaries.

What is tested:

   - Daily aggregation of total sleep hours

   - Daily aggregation of total workout calories

   - Correct classification of cross-midnight workouts
    (e.g., 11:30 PM PST → next day in UTC)

   - Days with only sleep records or only workout records

   - Multiple sleep entries summed correctly

   - Safe handling of missing fields
    (e.g., missing "calories_burned" defaults to 0)

These tests validate the correctness and resilience of the merging pipeline.

**`3. Correlation Metric Tests (metrics.py)`**

These tests ensure accurate calculation of the summary metric:
Average calories burned on days with sleep hours below a given threshold.

What is tested:

- Correct averaging of qualifying days

- Graceful handling when no days meet the threshold
(returns 0 instead of crashing)

- Correct behavior across multiple qualifying days

- Support for custom thresholds
(ensuring metric logic is not hardcoded to < 6 hours)

This confirms that the analytical layer remains configurable and accurate.

**`4. Edge Case Coverage`**

The suite includes tests targeting realistic but tricky edge cases:

- Daylight Savings Time transitions (PDT ↔ PST)

- Workouts logged near midnight

- Mixed-format timestamps

- Multiple events on the same day

- Records missing optional fields

- Assumed UTC timestamps with no timezone info

This reflects production-grade resilience to messy real-world data.

### How Tests Are Run

All tests can be executed using:
```bash
python3 -m pytest -v
```
This automatically discovers all test files within the tests/ directory and presents verbose results.

## AI Assistance & Disclosure
#### Purpose of AI Assitance
I used AI tools to support, not replace my engineering work.
Tools like Gemini and ChatGPT served as accelerants for:
- Weighing pro's and con's during design decisions
- Clarifying Python best practices
- Brainstorming edge cases for robust testing
- Drafting initial test case ideas
- Strengthening documentation clarity and README structure
- Improving code readability, like refactoring variable names and possibly adding type hints.

All code in the repository, including the normalization logic, merge functions, correlation analysis, and CLI interface were written, understood, executed, and debugged by me. 

#### What AI Did Not Do

To maintain authenticity of technical work:

- AI did not write the core logic of the project
- AI did not run or validate the code, all testing and debugging were performed manually
- AI did not make architectural decisions; these were designed based on my reasoning and requirements
- AI did not interact with or modify datasets directly

Every decision in the repository reflects my understanding of the underlying engineering principles, including timezone handling, dataset merging, and metric computation.

## Limitations and Future Enhancements

### Current Limitations
This project meets the core objectives from the description, however, there are several opportunities to extend functionality, improve robustness and increase real world applications. I focused on correctness and modularity rather than scale. In this section I will discuss some of the limitations.

**`1. Limited Dataset Size`**

This project uses small synthetic JSON files designed for demonstration and clarity. Real health datasets are often:
- Larger
- Spread across multiple sources with inconsistent schemas
- Messy or Incomplete
Given these reasons, I chose to focus on correctness over scale.

**`2. No Data Validation Layer Beyond Required Fields`**

Currently, the merge logic gracefully handles missing fields, but the system does not:
- Validate record schemas
- Reject ill-formatted entries
- Warn about inconsistent data

In the future, adding schema validation or input contracts, e.g. using Pydantic, would increase reliability.

**`3. Dependent on Implicit Timezone Parsing Rules`**

The project relies on **`dateutil`** for DST interpretation and timezone correction. While robust, this may produce unexpected behavior if:
- The input uses uncommon timezone abbreviations
- Historical timezone data changes (rare but possible)
- Timestamps have ambiguous or incorrect timezone info

Explicit timezone metadata in the dataset would remove this dependency.

### Future Work

**`1.Add Schema Validation for Inputs`**

Introduce strong validation using:
- Pydantic models
- Marshmallow schemas
- Or custom type-safe dataclasses
This would enforce structure and catch malformed entries early.

**`2.Improve Performance for Large Datasets`**

Possible improvements:
- Streaming JSON processing
- Batch normalization
- Async I/O for loading large files
- Switching to a lightweight database 

**`3.Expand the CLI or Create a Web Interface`**

Potential features:
- Subcommands for plotting, exporting results, or filtering datasets
- A FastAPI or Flask-based Web API
- A browser-based dashboard for exploring merged data

**`4.Add Continuous Integration & Code Quality Tools`**

Enhancements for production readiness:
- GitHub Actions for automated testing
- Black/Flake8 for formatting and linting
- Pre-commit hooks for consistency

## Summary
This project brings together sleep and workout data from different sources and makes them consistent by normalizing all timestamps to UTC. After normalization, the data is merged by day and used to calculate a clear, meaningful metric: average calories burned on days with low sleep. The design is intentionally modular, allowing each component, normalization, merging, and analysis, to stay focused and easy to test.

Overall, the project demonstrates reliable handling of real-world time data, thoughtful separation of responsibilities, and a straightforward approach to extracting insights from fragmented inputs.








