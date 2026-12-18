"""FitPlate: a personalised calorie, macro and meal-plan helper (Streamlit)."""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd
import streamlit as st

from fitplate.calculator import (
    ACTIVITY_LEVELS,
    GOALS,
    bmi,
    bmi_category,
    bmr,
    macro_targets,
    target_calories,
    tdee,
    water_litres,
)
from fitplate.planner import (
    DIETS,
    MEAL_ORDER,
    day_totals,
    generate_plan,
    load_foods,
    meal_totals,
    plan_to_dataframe,
)

DATA_PATH = Path(__file__).parent / "data" / "foods.csv"

st.set_page_config(page_title="FitPlate", page_icon="🥗", layout="wide")


@st.cache_data
def get_foods() -> pd.DataFrame:
    return load_foods(DATA_PATH)


if "seed" not in st.session_state:
    st.session_state.seed = 42

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("Your details")
    sex = st.radio("Sex", ["Male", "Female"], horizontal=True)
    age = st.number_input("Age (years)", 15, 90, 25)
    height = st.number_input("Height (cm)", 120, 220, 170)
    weight = st.number_input("Weight (kg)", 30.0, 250.0, 70.0, step=0.5)
    activity = st.selectbox("Activity level", list(ACTIVITY_LEVELS), index=2)
    goal = st.selectbox("Goal", list(GOALS), index=1)
    diet = st.selectbox("Diet preference", DIETS)
    if st.button("🔀 Shuffle meals", use_container_width=True):
        st.session_state.seed = random.randint(0, 10**6)

# ------------------------------------------------------------ calculations
bmi_value = bmi(weight, height)
bmr_value = bmr(sex, weight, height, age)
tdee_value = tdee(bmr_value, activity)
calories = target_calories(tdee_value, goal, sex)
macros = macro_targets(calories, weight, goal)
plan = generate_plan(get_foods(), diet, calories, st.session_state.seed)

# --------------------------------------------------------------------- UI
st.title("🥗 FitPlate")
st.caption("Know your numbers. Eat to your goal.")

tab_overview, tab_plan, tab_tips = st.tabs(["📊 Overview", "🍽️ Meal plan", "💡 Tips"])

with tab_overview:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("BMI", f"{bmi_value:.1f}", bmi_category(bmi_value), delta_color="off")
    c2.metric("BMR", f"{bmr_value:,.0f} kcal")
    c3.metric("Maintenance (TDEE)", f"{tdee_value:,.0f} kcal")
    c4.metric("Daily target", f"{calories:,} kcal")

    st.subheader("Daily macro targets")
    m1, m2, m3 = st.columns(3)
    m1.metric("Protein", f"{macros['Protein']} g")
    m2.metric("Carbs", f"{macros['Carbs']} g")
    m3.metric("Fat", f"{macros['Fat']} g")

    macro_kcal = pd.DataFrame(
        {
            "Calories": [
                macros["Protein"] * 4,
                macros["Carbs"] * 4,
                macros["Fat"] * 9,
            ]
        },
        index=["Protein", "Carbs", "Fat"],
    )
    st.bar_chart(macro_kcal)
    st.info(f"💧 Aim for about **{water_litres(weight)} L** of water per day.")

with tab_plan:
    st.write(f"A **{diet.lower()}** plan for about **{calories:,} kcal**. Use *Shuffle meals* in the sidebar for new ideas.")
    for meal in MEAL_ORDER:
        items = plan[meal]
        totals = meal_totals(items)
        st.subheader(f"{meal} · {totals['kcal']} kcal")
        table = pd.DataFrame(
            [
                {
                    "Food": i["name"],
                    "Portion": f"{i['qty']:g} x {i['serving']}",
                    "Calories": i["kcal"],
                    "Protein (g)": i["protein"],
                    "Carbs (g)": i["carbs"],
                    "Fat (g)": i["fat"],
                }
                for i in items
            ]
        )
        st.dataframe(table, hide_index=True)

    day = day_totals(plan)
    st.subheader("Day total")
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Calories", f"{day['kcal']}", f"{day['kcal'] - calories:+d} vs target", delta_color="off")
    d2.metric("Protein", f"{day['protein']} g")
    d3.metric("Carbs", f"{day['carbs']} g")
    d4.metric("Fat", f"{day['fat']} g")

    st.download_button(
        "⬇️ Download plan (CSV)",
        plan_to_dataframe(plan).to_csv(index=False),
        file_name="fitplate_meal_plan.csv",
        mime="text/csv",
    )

with tab_tips:
    st.markdown(
        """
- Aim for **0.25-0.5 kg of weight change per week**; faster is rarely sustainable.
- Spread protein across all meals to stay full and protect muscle.
- Keep portions honest: measure rice, oil and snacks for the first couple of weeks.
- Sleep 7-9 hours; poor sleep makes hunger harder to manage.
- Re-check your numbers every 4-6 weeks as your weight changes.
"""
    )

st.divider()
st.caption(
    "FitPlate gives general estimates for healthy adults, not medical advice. "
    "Talk to a doctor or registered dietitian before major diet changes, "
    "especially if you are pregnant, have a medical condition, or are under 18."
)
