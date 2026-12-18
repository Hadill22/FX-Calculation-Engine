import pandas as pd

from app.history_engine import HistoryEngine
from app.position_engine import calculate_positions


HISTORY_FILE = "data/position_history.xlsx"


history_engine = HistoryEngine(
    HISTORY_FILE
)


movements = pd.DataFrame({
    "Intervalle": [
        "08:30",
        "09:00",
        "08:30",
        "09:00",
    ],
    "Devise Engagement": [
        "EUR",
        "EUR",
        "USD",
        "USD",
    ],
    "Mouvement": [
        100000,
        -25000,
        500000,
        -100000,
    ],
})


result = calculate_positions(
    movements,
    history_engine=history_engine,
    calculation_date="2026-08-20",
)


print("================================")
print("POSITION + HISTORY ENGINE OK")
print("================================")

print(result.to_string(index=False))