
import streamlit as st
import pandas as pd
import json
from datetime import date

from logic import (
    load_data, add_habit, update_habit,
    toggle_habit, delete_habit,
    get_stats, get_weekly_progress, get_streak
)

st.set_page_config(
    page_title="HabitTrack",
    page_icon="📘",
    layout="wide"
)

# Load data into session state
if "habits" not in st.session_state:
    st.session_state.habits = load_data()

habits = st.session_state.habits
today = str(date.today())

# Styling
st.markdown("""
<style>
.stApp {
    background-color: #F5F8FF;
}
h1, h2, h3 {
    color: #174A91;
}
</style>
""", unsafe_allow_html=True)

# Header
st.title("HabitTrack")
st.caption("Daily Habit & Productivity Management System")

st.info(
    "Problem Statement: HabitTrack helps students "
    "who struggle to maintain consistent daily habits "
    "by recording activities and monitoring their progress."
)

st.write("Today:", date.today().strftime("%d %B %Y"))

# Navigation
tab1, tab2, tab3 = st.tabs([
    "Dashboard",
    "Manage Habits",
    "Analytics"
])

# ---------------- DASHBOARD ----------------
with tab1:
    st.header("Daily Dashboard")

    total, done, pending, progress = get_stats(habits)

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Habits", total)
    col2.metric("Completed", done)
    col3.metric("Pending", pending)

    st.subheader("Daily Progress")
    st.progress(progress / 100)
    st.write(f"Completion Rate: {progress:.0f}%")

    st.subheader("Today's Activities")

    if not habits:
        st.info("No habits available. Add a habit first.")
    else:
        for h in habits:
            status = (
                "Completed"
                if today in h["completed_dates"]
                else "Pending"
            )

            st.write(
                f"**{h['name']}** | {h['category']} | {status}"
            )

    st.subheader("Weekly Completion")

    weekly = pd.DataFrame(get_weekly_progress(habits))
    st.line_chart(weekly, x="Date", y="Completed")

# ---------------- MANAGE HABITS ----------------
with tab2:
    st.header("Manage Your Habits")

    st.subheader("Add New Habit")

    with st.form("add_form"):
        name = st.text_input("Habit Name")

        category = st.selectbox(
            "Category",
            ["Health", "Learning", "Productivity", "Personal"]
        )

        submitted = st.form_submit_button("Add Habit")

        if submitted:
            success, message = add_habit(
                habits, name, category
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.warning(message)

    st.divider()

    st.subheader("Habit List")

    search = st.text_input("Search Habit")

    category_filter = st.selectbox(
        "Filter Category",
        ["All", "Health", "Learning", "Productivity", "Personal"]
    )

    status_filter = st.selectbox(
        "Filter Status",
        ["All", "Completed", "Pending"]
    )

    filtered = []

    for h in habits:
        if search.lower() not in h["name"].lower():
            continue

        if category_filter != "All":
            if h["category"] != category_filter:
                continue

        is_done = today in h["completed_dates"]

        if status_filter == "Completed" and not is_done:
            continue

        if status_filter == "Pending" and is_done:
            continue

        filtered.append(h)

    if not filtered:
        st.info("No matching habits found.")

    for h in filtered:
        with st.expander(
            f"{h['name']} - {h['category']}"
        ):
            is_done = today in h["completed_dates"]

            if st.button(
                "Undo Completion" if is_done else "Mark as Done",
                key=f"done_{h['id']}"
            ):
                toggle_habit(habits, h["id"])
                st.rerun()

            st.write(
                "Current Status:",
                "Completed" if is_done else "Pending"
            )

            st.write(
                "Current Streak:",
                get_streak(h),
                "days"
            )

            with st.form(f"edit_{h['id']}"):
                new_name = st.text_input(
                    "Edit Name",
                    value=h["name"]
                )

                categories = [
                    "Health", "Learning",
                    "Productivity", "Personal"
                ]

                new_category = st.selectbox(
                    "Edit Category",
                    categories,
                    index=categories.index(h["category"])
                )

                save_button = st.form_submit_button("Save Changes")

                if save_button:
                    success, message = update_habit(
                        habits, h["id"],
                        new_name, new_category
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.warning(message)

            if st.button(
                "Delete Habit",
                key=f"delete_{h['id']}"
            ):
                st.session_state.habits, success = delete_habit(
                    habits, h["id"]
                )

                if success:
                    st.rerun()
                else:
                    st.error("Habit not found.")

# ---------------- ANALYTICS ----------------
with tab3:
    st.header("Habit Analytics")

    total, done, pending, progress = get_stats(habits)

    col1, col2 = st.columns(2)

    col1.metric("Daily Completion", f"{progress:.0f}%")
    col2.metric("Total Habits", total)

    st.subheader("Weekly Progress")

    weekly = pd.DataFrame(get_weekly_progress(habits))
    st.bar_chart(weekly, x="Date", y="Completed")

    st.subheader("Category Summary")

    categories = {}

    for h in habits:
        category = h["category"]
        categories[category] = categories.get(category, 0) + 1

    if categories:
        category_data = pd.DataFrame([
            {"Category": key, "Habits": value}
            for key, value in categories.items()
        ])

        st.bar_chart(
            category_data,
            x="Category",
            y="Habits"
        )

    st.subheader("Habit Consistency")

    for h in habits:
        st.write(
            f"**{h['name']}**: {get_streak(h)} consecutive days"
        )

    st.divider()

    st.subheader("Export Data")

    json_data = json.dumps(habits, indent=4)

    st.download_button(
        "Download Habit Data (JSON)",
        data=json_data,
        file_name="habittrack_data.json",
        mime="application/json"
    )

    csv_data = pd.DataFrame(habits).to_csv(index=False)

    st.download_button(
        "Download Habit Data (CSV)",
        data=csv_data,
        file_name="habittrack_data.csv",
        mime="text/csv"
    )

# Footer
st.divider()
st.caption("HabitTrack | Daily Habit Management System")
