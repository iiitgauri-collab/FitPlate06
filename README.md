# 🥗 FitPlate

**Know your numbers. Eat to your goal.**

FitPlate is a [Streamlit](https://streamlit.io) web app that turns a few personal details into a daily calorie target, macro split, and a ready-to-use Indian-style meal plan.

🔗 **Live app:** https://fitplate06.streamlit.app/

## Features

- **Body metrics:** BMI with category, BMR (Mifflin-St Jeor) and TDEE for your activity level
- **Goal-based calories:** lose weight, maintain, or gain muscle, with a safe minimum calorie floor
- **Macro targets:** daily protein, carbs and fat in grams
- **Meal plan generator:** breakfast, lunch, snack and dinner, with portions scaled to your calorie target
- **Diet preferences:** vegetarian, non-vegetarian, or vegan
- **Shuffle button:** get a fresh plan in one click
- **CSV download** of your plan and a **daily water goal**

## Project structure

```
fitplate06/
├── app.py                  # Streamlit user interface
├── fitplate/
│   ├── calculator.py       # BMI, BMR, TDEE, calories, macros, water
│   └── planner.py          # Meal plan generator
├── data/
│   └── foods.csv           # Food database (edit to add your own foods)
├── tests/
│   └── test_fitplate.py    # Unit tests (pytest)
├── .streamlit/config.toml  # Theme
├── .github/workflows/ci.yml# Runs tests on every push
├── requirements.txt
├── requirements-dev.txt
├── LICENSE
└── README.md
```

## Run locally

```bash
git clone https://github.com/<your-username>/fitplate06.git
cd fitplate06

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Choose your repository, branch `main`, and main file path `app.py`.
4. Click **Deploy**. Streamlit installs `requirements.txt` automatically.

Free apps go to sleep after a period of inactivity. Visit the URL and click the wake-up button to restart it.

## How it works

| Metric | Method |
| --- | --- |
| BMI | weight (kg) / height (m)² with WHO adult categories |
| BMR | Mifflin-St Jeor equation |
| TDEE | BMR × activity multiplier (1.2 to 1.9) |
| Target calories | TDEE − 500 (lose), TDEE (maintain), TDEE + 300 (gain); minimum 1500 kcal (male) / 1200 kcal (female) |
| Protein | 1.4 to 1.8 g per kg body weight, capped at 35% of calories |
| Fat / Carbs | Fat is 25% of calories, carbs fill the remainder |
| Water | about 35 ml per kg body weight |

## Customise the food database

Add rows to `data/foods.csv`:

| Column | Meaning |
| --- | --- |
| `name` | Food name |
| `meals` | Where it can appear: `breakfast`, `lunch`, `dinner`, `snack` (join with `\|`) |
| `role` | `main`, `extra`, `staple`, `protein`, `veggie`, or `snack` |
| `diet` | `vegan`, `vegetarian`, or `nonveg` |
| `serving` | Serving description |
| `kcal`, `protein`, `carbs`, `fat` | Values per serving (grams for macros) |

Nutrition values are approximate. Adjust them to match your own recipes.

## Roadmap

- [ ] Weekly meal plans and grocery list
- [ ] Weight progress tracking
- [ ] Search and log your own foods
- [ ] Regional cuisine packs

## Contributing

Issues and pull requests are welcome. Please run `pytest` before opening a PR.

## Disclaimer

FitPlate provides general estimates for healthy adults and is **not medical advice**. Consult a doctor or registered dietitian before making major diet changes, especially if you are pregnant, have a medical condition, or are under 18.

## License

Released under the [MIT License](LICENSE).
