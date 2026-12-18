from app.pipeline import FXPipeline


FILE = "data/Hadil Spot(5).xlsx"


try:

    pipeline = FXPipeline(
        "data/position_history.xlsx"
    )

    result = pipeline.calculate(
        transaction_file=FILE,
        calculation_date="2026-08-20",
        interval_minutes=30,
    )

    print("================================")
    print("PIPELINE APPLICATION OK")
    print("================================")

    print(
        f"Nombre de lignes : {len(result)}"
    )

    print("\nRésultat :")

    print(
        result.to_string(index=False)
    )


except Exception as error:

    print("\nERREUR :", error)