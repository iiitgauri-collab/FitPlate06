"""Builds a one-day meal plan from the food table in data/foods.csv."""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

MEAL_ORDER = ["Breakfast", "Lunch", "Snack", "Dinner"]

# Share of daily calories for each meal.
MEAL_SHARE = {"Breakfast": 0.25, "Lunch": 0.35, "Snack": 0.10, "Dinner": 0.30}

# (meal tag in CSV, roles to fill). A role of None means "any item tagged for this meal".
MEAL_SPECS: dict[str, tuple[str, list[str | None]]] = {
    "Breakfast": ("breakfast", ["main", "extra"]),
    "Lunch": ("lunch", ["staple", "protein", "veggie"]),
    "Snack": ("snack", [None, None]),
    "Dinner": ("dinner", ["staple", "protein", "veggie"]),
}

DIETS = ["Vegetarian", "Non-vegetarian", "Vegan"]

_ALLOWED = {
    "Vegan": {"vegan"},
    "Vegetarian": {"vegan", "vegetarian"},
    "Non-vegetarian": {"vegan", "vegetarian", "nonveg"},
}


def load_foods(path: str | Path) -> pd.DataFrame:
    """Load the food table. `meals` becomes a list of meal tags."""
    foods = pd.read_csv(path)
    foods["meals"] = foods["meals"].str.split("|")
    return foods


def _round_quarter(x: float) -> float:
    return round(x * 4) / 4


def generate_plan(
    foods: pd.DataFrame, diet: str, target_kcal: float, seed: int = 0
) -> dict[str, list[dict]]:
    """Return {meal: [item, ...]} with portions scaled toward each meal's calorie share."""
    rng = random.Random(seed)
    allowed = foods[foods["diet"].isin(_ALLOWED[diet])]
    used: set[str] = set()
    plan: dict[str, list[dict]] = {}

    for meal in MEAL_ORDER:
        tag, roles = MEAL_SPECS[meal]
        pool = allowed[allowed["meals"].apply(lambda m: tag in m)]
        chosen = []
        for role in roles:
            candidates = pool if role is None else pool[pool["role"] == role]
            names = {c["name"] for c in chosen}
            fresh = candidates[~candidates["name"].isin(used | names)]
            if fresh.empty:  # fall back to repeats if the pool is small
                fresh = candidates[~candidates["name"].isin(names)]
            if fresh.empty:
                continue
            row = foods.loc[rng.choice(fresh.index.tolist())]
            chosen.append(row)
            used.add(row["name"])

        base_kcal = sum(r["kcal"] for r in chosen)
        if base_kcal == 0:
            plan[meal] = []
            continue
        factor = min(max(target_kcal * MEAL_SHARE[meal] / base_kcal, 0.5), 2.0)
        qty = max(_round_quarter(factor), 0.5)
        plan[meal] = [
            {
                "name": r["name"],
                "serving": r["serving"],
                "qty": qty,
                "kcal": round(r["kcal"] * qty),
                "protein": round(r["protein"] * qty, 1),
                "carbs": round(r["carbs"] * qty, 1),
                "fat": round(r["fat"] * qty, 1),
            }
            for r in chosen
        ]
    return plan


def meal_totals(items: list[dict]) -> dict[str, float]:
    return {
        "kcal": sum(i["kcal"] for i in items),
        "protein": round(sum(i["protein"] for i in items), 1),
        "carbs": round(sum(i["carbs"] for i in items), 1),
        "fat": round(sum(i["fat"] for i in items), 1),
    }


def day_totals(plan: dict[str, list[dict]]) -> dict[str, float]:
    all_items = [i for items in plan.values() for i in items]
    return meal_totals(all_items)


def plan_to_dataframe(plan: dict[str, list[dict]]) -> pd.DataFrame:
    """Flatten a plan into a table (used for display and CSV download)."""
    rows = [
        {
            "Meal": meal,
            "Food": i["name"],
            "Serving": i["serving"],
            "Qty": i["qty"],
            "Calories": i["kcal"],
            "Protein (g)": i["protein"],
            "Carbs (g)": i["carbs"],
            "Fat (g)": i["fat"],
        }
        for meal in MEAL_ORDER
        for i in plan.get(meal, [])
    ]
    return pd.DataFrame(rows)
