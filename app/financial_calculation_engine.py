import pandas as pd


class FinancialCalculationEngine:
    """
    Moteur des calculs financiers du système FX.
    """

    def __init__(self):
        pass

    def calculate_prix_de_revient(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Prix de revient = CVC Position fournie par le système.
        """

        if "CVC Position" not in df.columns:
            raise ValueError(
                "La colonne 'CVC Position' est absente."
            )

        result = df.copy()

        result["Prix de revient"] = (
            result["CVC Position"]
        )

        return result

    def calculate_montant_cm(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Le Montant CMP n'est pas utilisé dans les calculs.
        """

        return df.copy()

    def calculate_montant(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Le Montant provient des transactions du système.

        Il n'est pas recalculé par le moteur financier.
        """

        if "Montant" not in df.columns:
            raise ValueError(
                "La colonne 'Montant' est absente."
            )

        return df.copy()

    def calculate_position_reevaluation(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Position de réévaluation =
        Position × Cours de réévaluation.
        """

        required_columns = [
            "Position",
            "Cours de réévaluation"
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Colonnes absentes : {missing_columns}"
            )

        result = df.copy()

        result["Position de réévaluation"] = (
            result["Position"]
            * result["Cours de réévaluation"]
        )

        return result

    def calculate_resultat(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Résultat =
        Position de réévaluation - Prix de revient.
        """

        required_columns = [
            "Position de réévaluation",
            "Prix de revient"
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Colonnes absentes : {missing_columns}"
            )

        result = df.copy()

        result["Résultat"] = (
            result["Position de réévaluation"]
            - result["Prix de revient"]
        )

        return result

    def calculate_ratio_reglementaire(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Ratio réglementaire =
        (Position de réévaluation × 100)
        / Fonds propres.
        """

        required_columns = [
            "Position de réévaluation",
            "Fonds propres"
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Colonnes absentes : {missing_columns}"
            )

        result = df.copy()

        if (result["Fonds propres"] == 0).any():
            raise ValueError(
                "Impossible de calculer le ratio réglementaire : "
                "les Fonds propres ne peuvent pas être égaux à zéro."
            )

        result["Ratio réglementaire"] = (
            result["Position de réévaluation"]
            * 100
            / result["Fonds propres"]
        )

        return result