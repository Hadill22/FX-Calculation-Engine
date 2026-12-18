import pandas as pd

from app.interval_engine import assign_intervals


test_data = pd.DataFrame({
    "Impact": [
        "08:00:00",
        "08:15:30",
        "08:29:59",
        "08:30:00",
        "08:32:15",
        "08:59:59",
        "09:00:00",
    ],
    "Devise Engagement": [
        "EUR",
        "EUR",
        "EUR",
        "EUR",
        "EUR",
        "EUR",
        "EUR",
    ],
    "Montant": [
        100,
        200,
        300,
        400,
        500,
        600,
        700,
    ],
})


result = assign_intervals(
    test_data,
    interval_minutes=30
)

print(result.to_string(index=False))