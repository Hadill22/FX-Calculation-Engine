from app.import_engine import load_transactions
from app.interval_engine import assign_intervals
from app.movement_engine import calculate_movements
from app.position_engine import calculate_positions
from app.history_engine import HistoryEngine


FILE = "data/Hadil Spot(5).xlsx"

HISTORY_FILE = "data/position_history.xlsx"

# Date du traitement en cours.
# À terme, elle sera déterminée automatiquement.
CALCULATION_DATE = "2026-08-20"

# Intervalle paramétrable
INTERVAL_MINUTES = 30


try:

    # ============================================
    # 1. IMPORT
    # ============================================

    transactions = load_transactions(FILE)

    # ============================================
    # 2. INTERVALLE
    # ============================================

    transactions = assign_intervals(
        transactions,
        interval_minutes=INTERVAL_MINUTES
    )

    # ============================================
    # 3. MOUVEMENT
    # ============================================

    movements = calculate_movements(
        transactions
    )

    # ============================================
    # 4. HISTORIQUE
    # ============================================

    history_engine = HistoryEngine(
        HISTORY_FILE
    )

    # ============================================
    # 5. POSITION
    # ============================================

    positions = calculate_positions(
        movements,
        history_engine=history_engine,
        calculation_date=CALCULATION_DATE
    )

    # ============================================
    # AFFICHAGE
    # ============================================

    print("================================")
    print("PIPELINE FX OK")
    print("================================")

    print(
        f"Date de calcul : {CALCULATION_DATE}"
    )

    print(
        f"Intervalle : {INTERVAL_MINUTES} minutes"
    )

    print(
        f"Transactions : {len(transactions)}"
    )

    print(
        f"Groupes mouvement : {len(movements)}"
    )

    print("\nPositions initiales récupérées :")

    opening_positions = (
        history_engine.get_last_positions(
            CALCULATION_DATE
        )
    )

    for devise, position in opening_positions.items():

        print(
            f"{devise} : {position:,.2f}"
        )

    print("\nRésultat :")

    print(
        positions.to_string(index=False)
    )


except Exception as error:

    print("\nERREUR :", error)
    