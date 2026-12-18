from app.import_engine import load_transactions
from app.interval_engine import assign_intervals
from app.movement_engine import calculate_movements


FILE = "data/Hadil Spot(5).xlsx"


try:

    # Étape 1 : import
    transactions = load_transactions(FILE)

    # Étape 2 : intervalle
    transactions = assign_intervals(
        transactions,
        interval_minutes=30
    )

    # Étape 3 : mouvement
    movements = calculate_movements(
        transactions
    )

    print("================================")
    print("MOUVEMENT FX OK")
    print("================================")

    print(
        f"Nombre de groupes "
        f"Intervalle + Devise : {len(movements)}"
    )

    print("\nPremiers mouvements :")

    print(
        movements.head(30).to_string(index=False)
    )


except Exception as error:

    print("\nERREUR :", error)