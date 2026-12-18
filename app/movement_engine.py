import pandas as pd


REQUIRED_COLUMNS = [
    "Intervalle",
    "Devise Engagement",
    "Montant",
]


def calculate_movements(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule le mouvement par intervalle et par devise.

    Règle métier actuelle :
        Mouvement = somme des Montants

    Le calcul est effectué séparément pour chaque :
        Intervalle + Devise Engagement

    Exemple :

        08:30 + EUR
            +100
            -20
            +50
            = +130

        08:30 + USD
            +500
            = +500
    """

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Colonnes manquantes : {missing_columns}"
        )

    result = (
        df.groupby(
            ["Intervalle", "Devise Engagement"],
            as_index=False
        )
        .agg(
            Mouvement=("Montant", "sum"),
            Nombre_Operations=("Montant", "count"),
        )
    )

    # Tri par intervalle puis par devise
    result = result.sort_values(
        by=["Intervalle", "Devise Engagement"]
    ).reset_index(drop=True)

    return result