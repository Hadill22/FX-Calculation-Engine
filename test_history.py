import pandas as pd

from app.history_engine import HistoryEngine


HISTORY_FILE = "data/position_history.xlsx"


history_engine = HistoryEngine(
    HISTORY_FILE
)


# Données historiques de test
test_positions = pd.DataFrame({
    "Date": [
        "2026-08-19",
        "2026-08-19",
        "2026-08-19",
    ],
    "Intervalle": [
        "13:30",
        "14:00",
        "14:00",
    ],
    "Devise Engagement": [
        "EUR",
        "EUR",
        "USD",
    ],
    "Position": [
        1500000,
        1650000,
        800000,
    ],
})


history_engine.save_history(
    test_positions
)


last_positions = history_engine.get_last_positions(
    "2026-08-20"
)


print("================================")
print("HISTORY ENGINE OK")
print("================================")

print(
    "Dernières positions :"
)

for devise, position in last_positions.items():
    print(
        f"{devise} : {position:,.2f}"
    )