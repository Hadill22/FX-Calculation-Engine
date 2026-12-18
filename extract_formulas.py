from openpyxl import load_workbook
from collections import defaultdict


FILE = "data/Hadil Spot(5).xlsx"


workbook = load_workbook(
    FILE,
    data_only=False
)


print("================================")
print("ANALYSE DES FORMULES EXCEL")
print("================================")


for sheet in workbook.worksheets:

    print(f"\n===== FEUILLE : {sheet.title} =====")

    formulas_by_column = defaultdict(list)

    for row in sheet.iter_rows():

        for cell in row:

            if (
                isinstance(cell.value, str)
                and cell.value.startswith("=")
            ):
                formulas_by_column[cell.column_letter].append(
                    (cell.coordinate, cell.value)
                )

    for column, formulas in formulas_by_column.items():

        print(
            f"\n--- COLONNE {column} "
            f"({len(formulas)} formules) ---"
        )

        # Afficher seulement les 10 premières
        for coordinate, formula in formulas[:10]:

            print(
                f"{coordinate} -> {formula}"
            )

        if len(formulas) > 10:
            print(
                f"... {len(formulas) - 10} autres formules"
            )