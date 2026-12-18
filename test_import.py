from app.import_engine import load_transactions
from app.interval_engine import assign_intervals


FILE = "data/Hadil Spot(5).xlsx"


try:

    # 1. Import
    transactions = load_transactions(FILE)

    print("================================")
    print("IMPORT FX OK")
    print("================================")

    print(f"Nombre de transactions : {len(transactions)}")

    # 2. Attribution des intervalles
    transactions = assign_intervals(
        transactions,
        interval_minutes=30
    )

    print("\n================================")
    print("INTERVALLE FX OK")
    print("================================")

    print("\nPremières transactions :")

    print(
        transactions[
            [
                "Impact",
                "Devise Engagement",
                "Montant",
                "Intervalle"
            ]
        ].head(20).to_string(index=False)
    )


except Exception as error:

    print("\nERREUR :", error)