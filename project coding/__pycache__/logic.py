
import json
from datetime import date, timedelta

FILE = "data.json"

DEFAULT_HABITS = [
    {"name": "Reading", "category": "Learning"},
    {"name": "Exercise", "category": "Health"},
    {"name": "Study", "category": "Learning"},
    {"name": "Drink Water", "category": "Health"},
    {"name": "Wake Up Early", "category": "Productivity"},
    {"name": "Clean Room", "category": "Personal"},
    {"name": "Learn English", "category": "Learning"},
    {"name": "Write Journal", "category": "Personal"},
    {"name": "Meditation", "category": "Health"},
    {"name": "Sleep on Time", "category": "Health"}
]


# Load and save data
def save_data(habits):
    with open(FILE, "w") as f:
        json.dump(habits, f, indent=4)


def load_data():
    try:
        with open(FILE, "r") as f:
            data = json.load(f)
            if data:
                return data
    except (FileNotFoundError, json.JSONDecodeError):
        pass

    habits = [
        {
            "id": i,
            "name": item["name"],
            "category": item["category"],
            "completed_dates": []
        }
        for i, item in enumerate(DEFAULT_HABITS, 1)
    ]

    save_data(habits)
    return habits


# Add a new habit
def add_habit(habits, name, category):
    if not name.strip():
        return False, "Habit name cannot be empty."

    for h in habits:
        if h["name"].lower() == name.strip().lower():
            return False, "Habit already exists."

    new_id = max([h["id"] for h in habits], default=0) + 1

    habits.append({
        "id": new_id,
        "name": name.strip(),
        "category": category,
        "completed_dates": []
    })

    save_data(habits)
    return True, "Habit added successfully."


# Edit a habit
def update_habit(habits, habit_id, name, category):
    if not name.strip():
        return False, "Name cannot be empty."

    for h in habits:
        if h["id"] == habit_id:
            for other in habits:
                if other["id"] != habit_id and other["name"].lower() == name.strip().lower():
                    return False, "Habit name already exists."

            h["name"] = name.strip()
            h["category"] = category

            save_data(habits)
            return True, "Habit updated."

    return False, "Habit not found."


# Mark habit as completed or undo
def toggle_habit(habits, habit_id):
    today = str(date.today())

    for h in habits:
        if h["id"] == habit_id:
            if today in h["completed_dates"]:
                h["completed_dates"].remove(today)
            else:
                h["completed_dates"].append(today)

            save_data(habits)
            return True

    return False


# Delete a habit
def delete_habit(habits, habit_id):
    updated = [h for h in habits if h["id"] != habit_id]

    if len(updated) == len(habits):
        return habits, False

    save_data(updated)
    return updated, True


# Calculate daily statistics
def get_stats(habits):
    today = str(date.today())

    total = len(habits)
    done = sum(today in h["completed_dates"] for h in habits)
    pending = total - done

    progress = done / total * 100 if total else 0

    return total, done, pending, progress


# Calculate weekly progress
def get_weekly_progress(habits):
    results = []

    for i in range(6, -1, -1):
        day = date.today() - timedelta(days=i)
        day_text = str(day)

        completed = sum(
            day_text in h["completed_dates"]
            for h in habits
        )

        results.append({
            "Date": day.strftime("%d %b"),
            "Completed": completed
        })

    return results


# Calculate current habit streak
def get_streak(habit):
    streak = 0
    day = date.today()

    while str(day) in habit["completed_dates"]:
        streak += 1
        day -= timedelta(days=1)

    return streak
