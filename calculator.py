"""Body metrics, calorie targets and macro targets.

All formulas are standard, widely used estimates (BMI, Mifflin-St Jeor BMR,
activity multipliers). They are guides, not medical advice.
"""
from __future__ import annotations

ACTIVITY_LEVELS: dict[str, float] = {
    "Sedentary (little or no exercise)": 1.2,
    "Lightly active (1-3 days/week)": 1.375,
    "Moderately active (3-5 days/week)": 1.55,
    "Very active (6-7 days/week)": 1.725,
    "Athlete (hard training twice a day)": 1.9,
}

# Daily calorie adjustment relative to maintenance (TDEE).
GOALS: dict[str, int] = {
    "Lose weight": -500,
    "Maintain weight": 0,
    "Gain muscle": 300,
}

# Grams of protein per kg of body weight for each goal.
PROTEIN_PER_KG: dict[str, float] = {
    "Lose weight": 1.8,
    "Maintain weight": 1.4,
    "Gain muscle": 1.8,
}

CALORIE_FLOOR = {"Male": 1500, "Female": 1200}


def bmi(weight_kg: float, height_cm: float) -> float:
    """Body Mass Index = kg / m^2."""
    height_m = height_cm / 100
    return weight_kg / (height_m**2)


def bmi_category(value: float) -> str:
    """WHO adult BMI category."""
    if value < 18.5:
        return "Underweight"
    if value < 25:
        return "Normal weight"
    if value < 30:
        return "Overweight"
    return "Obese"


def bmr(sex: str, weight_kg: float, height_cm: float, age: int) -> float:
    """Basal metabolic rate using the Mifflin-St Jeor equation (kcal/day)."""
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if sex == "Male" else base - 161


def tdee(bmr_value: float, activity: str) -> float:
    """Total daily energy expenditure."""
    return bmr_value * ACTIVITY_LEVELS[activity]


def target_calories(tdee_value: float, goal: str, sex: str) -> int:
    """Daily calorie target for a goal, never below a safe minimum."""
    target = tdee_value + GOALS[goal]
    return int(round(max(target, CALORIE_FLOOR[sex])))


def macro_targets(calories: float, weight_kg: float, goal: str) -> dict[str, float]:
    """Split calories into protein / fat / carbs (grams).

    Protein is set per kg of body weight (capped at 35% of calories),
    fat is 25% of calories, and carbohydrates fill the rest.
    """
    protein_kcal = min(PROTEIN_PER_KG[goal] * weight_kg * 4, calories * 0.35)
    fat_kcal = calories * 0.25
    carb_kcal = max(calories - protein_kcal - fat_kcal, 0)
    return {
        "Protein": round(protein_kcal / 4),
        "Carbs": round(carb_kcal / 4),
        "Fat": round(fat_kcal / 9),
    }


def water_litres(weight_kg: float) -> float:
    """Rough daily water goal (about 35 ml per kg)."""
    return round(weight_kg * 0.035, 1)
