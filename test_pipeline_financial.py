import pandas as pd

from app.import_engine import load_transactions
from app.interval_engine import assign_intervals
from app.movement_engine import calculate_movements
from app.position_engine import calculate_positions
from app.financial_calculation_engine import FinancialCalculationEngine
from app.history_engine import HistoryEngine


FILE = "data/Hadil Spot(5).xlsx"
HISTORY_FILE = "data/position_history.xlsx"

INTERVAL_MINUTES = 30


try:

    # ==========================================
    # 1. IMPORT
    # ==========================================

    transactions = load_transactions(FILE)

    # ==========================================
    # 2. INTERVALLE
    # ==========================================

    transactions = assign_intervals(
        transactions,
        interval_minutes=INTERVAL_MINUTES
    )

    # ==========================================
    # 3. MOUVEMENT
    # ==========================================

    movements = calculate_movements(
        transactions
    )

    # ==========================================
    # 4. POSITION
    # ==========================================

    history_engine = HistoryEngine(
        HISTORY_FILE
    )

    date_calcul = "2026-08-20"

    opening_positions = (
        history_engine.get_last_positions(
            date_calcul
        )
    )

    positions = calculate_positions(
        movements,
        opening_positions
    )

    # ==========================================
    # 5. DONNÉES DE RÉFÉRENCE
    # ==========================================
    #
    # TEMPORAIRE POUR LE TEST.
    #
    # Ces valeurs devront ensuite venir
    # du système / frontend.
    #

    positions["CVC Position"] = positions["Position"]

    positions["Cours de réévaluation"] = 1.0

    positions["Fonds propres"] = 5_000_000.0

    # ==========================================
    # 6. MOTEUR FINANCIER
    # ==========================================

    financial_engine = FinancialCalculationEngine()

    # Prix de revient
    result = financial_engine.calculate_prix_de_revient(
        positions
    )

    # Position de réévaluation
    result = financial_engine.calculate_position_reevaluation(
        result
    )

    # Résultat
    result = financial_engine.calculate_resultat(
        result
    )

    # Ratio réglementaire
    result = financial_engine.calculate_ratio_reglementaire(
        result
    )

    # ==========================================
    # 7. AFFICHAGE
    # ==========================================

    print("================================")
    print("PIPELINE FINANCIER FX OK")
    print("================================")

    print(
        f"Date de calcul : {date_calcul}"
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

    print(
        f"Devises avec position : "
        f"{len(result['Devise Engagement'].unique())}"
    )

    print("\nRésultat financier :")

    columns = [
        "Intervalle",
        "Devise Engagement",
        "Mouvement",
        "Position",
        "CVC Position",
        "Cours de réévaluation",
        "Prix de revient",
        "Position de réévaluation",
        "Résultat",
        "Fonds propres",
        "Ratio réglementaire",
    ]

    print(
        result[columns].to_string(index=False)
    )


except Exception as error:

    print("\nERREUR :", error)