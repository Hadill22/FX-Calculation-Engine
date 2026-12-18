import pandas as pd

from app.history_engine import HistoryEngine


REQUIRED_COLUMNS = [
    "Intervalle",
    "Devise Engagement",
    "Mouvement",
]


def calculate_positions(
    movements: pd.DataFrame,
    opening_positions: dict[str, float] | None = None,
    history_engine: HistoryEngine | None = None,
    calculation_date: str | None = None,
) -> pd.DataFrame:
    """
    Calcule la position cumulative par devise.

    Règle métier :
        Position courante =
        Position précédente + Mouvement de l'intervalle

    Position initiale :
        - Si history_engine est fourni :
          récupération automatique de la dernière position
          du jour précédent depuis l'historique.
        - Sinon :
          utilisation de opening_positions.

    Chaque devise est calculée séparément.

    Exemple :

        EUR
        Position précédente = 1 000 000
        Mouvement = +50 000
        Position = 1 050 000
    """

    # ---------------------------------------------------------
    # 1. Vérification des colonnes
    # ---------------------------------------------------------

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in movements.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Colonnes manquantes : {missing_columns}"
        )

    # ---------------------------------------------------------
    # 2. Vérification de la source de position initiale
    # ---------------------------------------------------------

    if opening_positions is not None and not isinstance(
        opening_positions, dict
    ):
        raise TypeError(
            "opening_positions doit être un dictionnaire."
        )

    # ---------------------------------------------------------
    # 3. DataFrame vide
    # ---------------------------------------------------------

    if movements.empty:
        return pd.DataFrame(
            columns=[
                "Intervalle",
                "Devise Engagement",
                "Mouvement",
                "Position Précédente",
                "Position",
            ]
        )

    # ---------------------------------------------------------
    # 4. Copie des mouvements
    # ---------------------------------------------------------

    result = movements.copy()

    result["Position Précédente"] = 0.0
    result["Position"] = 0.0

    # ---------------------------------------------------------
    # 5. Récupération automatique des positions initiales
    # ---------------------------------------------------------

    if history_engine is not None:

        if calculation_date is None:
            raise ValueError(
                "calculation_date est obligatoire lorsque "
                "history_engine est utilisé."
            )

        opening_positions = (
            history_engine.get_last_positions(
                calculation_date
            )
        )

    elif opening_positions is None:

        opening_positions = {}

    # ---------------------------------------------------------
    # 6. Calcul séparé par devise
    # ---------------------------------------------------------

    for devise in result["Devise Engagement"].unique():

        devise_mask = (
            result["Devise Engagement"] == devise
        )

        devise_rows = result.loc[devise_mask]

        # Position de départ de la devise
        position = float(
            opening_positions.get(
                devise,
                0.0
            )
        )

        # Calcul cumulatif
        for index in devise_rows.index:

            mouvement = float(
                result.loc[index, "Mouvement"]
            )

            # Position avant le mouvement
            result.loc[
                index,
                "Position Précédente"
            ] = position

            # Nouvelle position
            position = position + mouvement

            result.loc[
                index,
                "Position"
            ] = position

    return result 