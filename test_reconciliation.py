from app.import_engine import (
    load_transactions,
    load_system_data,
)
from app.interval_engine import assign_intervals
from app.movement_engine import calculate_movements
from app.position_engine import calculate_positions
from app.history_engine import HistoryEngine
from app.system_data_engine import SystemDataEngine


TRANSACTION_FILE = "data/Hadil Spot(5).xlsx"
HISTORY_FILE = "data/position_history.xlsx"
CALCULATION_DATE = "2026-07-23"


# 1. Transactions
transactions = load_transactions(
    TRANSACTION_FILE
)

# 2. Intervalles
transactions = assign_intervals(
    transactions,
    interval_minutes=30,
)

# 3. Mouvements
movements = calculate_movements(
    transactions
)

# 4. Historique
history = HistoryEngine(
    HISTORY_FILE
)

opening_positions = history.get_last_positions(
    CALCULATION_DATE
)

# 5. Positions calculées
positions = calculate_positions(
    movements,
    opening_positions,
)

# 6. Données système
system_data = load_system_data(
    TRANSACTION_FILE
)

system_engine = SystemDataEngine(
    system_data
)


# 7. Rapprochement
rows = []

for _, row in positions.iterrows():

    system_row = system_engine.get_system_data(
        calculation_date=CALCULATION_DATE,
        time=f"{row['Intervalle']}:00",
        devise=row["Devise Engagement"],
    )

    result = row.to_dict()

    if system_row is None:
        result["Position système"] = None
        result["Prix Réévaluation"] = None
        result["CVC Position"] = None
        result["Écart Position"] = None
    else:
        result["Position système"] = (
            system_row["Position système"]
        )

        result["Prix Réévaluation"] = (
            system_row["Prix Réévaluation"]
        )

        result["CVC Position"] = (
            system_row["CVC Position"]
        )

        result["Écart Position"] = (
            row["Position"]
            - system_row["Position système"]
        )

    rows.append(result)


result_df = __import__("pandas").DataFrame(rows)


print("RECONCILIATION OK")
print(
    result_df[
        [
            "Intervalle",
            "Devise Engagement",
            "Mouvement",
            "Position",
            "Position système",
            "Écart Position",
            "Prix Réévaluation",
            "CVC Position",
        ]
    ].to_string(index=False)
)