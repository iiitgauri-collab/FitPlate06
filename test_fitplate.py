from pathlib import Path

import pytest

from fitplate.calculator import (
    bmi,
    bmi_category,
    bmr,
    macro_targets,
    target_calories,
    tdee,
    water_litres,
)
from fitplate.planner import DIETS, MEAL_ORDER, day_totals, generate_plan, load_foods

FOODS = load_foods(Path(__file__).resolve().parents[1] / "data" / "foods.csv")


def test_bmi_and_category():
    value = bmi(70, 175)
    assert value == pytest.approx(22.86, abs=0.01)
    assert bmi_category(value) == "Normal weight"
    assert bmi_category(17) == "Underweight"
    assert bmi_category(27) == "Overweight"
    assert bmi_category(32) == "Obese"


def test_bmr_mifflin_st_jeor():
    assert bmr("Male", 80, 175, 30) == pytest.approx(1748.75)
    assert bmr("Female", 60, 165, 28) == pytest.approx(1330.25)


def test_target_calories_respects_floor():
    assert target_calories(1400, "Lose weight", "Female") == 1200
    assert target_calories(2200, "Maintain weight", "Male") == 2200
    assert target_calories(2200, "Gain muscle", "Male") == 2500


def test_macros_add_up_to_calories():
    macros = macro_targets(2000, 70, "Maintain weight")
    kcal = macros["Protein"] * 4 + macros["Carbs"] * 4 + macros["Fat"] * 9
    assert kcal == pytest.approx(2000, rel=0.02)


def test_water_goal():
    assert water_litres(70) == 2.5


def test_tdee_uses_activity_multiplier():
    assert tdee(1500, "Sedentary (little or no exercise)") == pytest.approx(1800)


@pytest.mark.parametrize("diet", DIETS)
def test_plan_has_all_meals_and_hits_target(diet):
    plan = generate_plan(FOODS, diet, 2000, seed=7)
    assert list(plan) == MEAL_ORDER
    assert all(plan[m] for m in MEAL_ORDER)
    assert day_totals(plan)["kcal"] == pytest.approx(2000, rel=0.2)


def test_vegan_plan_has_no_animal_foods():
    plan = generate_plan(FOODS, "Vegan", 1800, seed=3)
    vegan_names = set(FOODS[FOODS["diet"] == "vegan"]["name"])
    assert all(i["name"] in vegan_names for items in plan.values() for i in items)


def test_same_seed_same_plan_and_different_seed_changes_it():
    assert generate_plan(FOODS, "Non-vegetarian", 2000, 1) == generate_plan(FOODS, "Non-vegetarian", 2000, 1)
    assert generate_plan(FOODS, "Non-vegetarian", 2000, 1) != generate_plan(FOODS, "Non-vegetarian", 2000, 2)
