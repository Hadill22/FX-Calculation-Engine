from pathlib import Path

import pandas as pd

from app.import_engine import load_transactions, load_system_data
from app.interval_engine import assign_intervals
from app.movement_engine import calculate_movements
from app.position_engine import calculate_positions
from app.history_engine import HistoryEngine
from app.financial_calculation_engine import FinancialCalculationEngine


class FXPipeline:
    """
    Pipeline principal du moteur FX.

    Flux :

        Excel
        -> Import Transactions
        -> Import Data système
        -> Intervalles
        -> Mouvements
        -> Historique
        -> Positions
        -> Données système
        -> Calculs financiers
    """

    def __init__(
        self,
        history_file: str | Path = "data/position_history.xlsx",
    ):
        self.history_engine = HistoryEngine(history_file)
        self.financial_engine = FinancialCalculationEngine()

    def calculate(
        self,
        transaction_file: str | Path,
        calculation_date: str | None = None,
        interval_minutes: int = 30,
        fonds_propres: float | None = None,
        financial_data: pd.DataFrame | None = None,
    ) -> pd.DataFrame:

        # ==================================================
        # 1. IMPORT TRANSACTIONS
        # ==================================================

        transactions = load_transactions(transaction_file)

        if transactions.empty:
            raise ValueError(
                "Le fichier ne contient aucune transaction."
            )

        # ==================================================
        # 2. IMPORT DONNÉES SYSTÈME
        # ==================================================

        if financial_data is None:
            financial_data = load_system_data(transaction_file)

        if financial_data.empty:
            raise ValueError(
                "La feuille Data ne contient aucune donnée système."
            )

        # ==================================================
        # 3. INTERVALLES
        # ==================================================

        transactions = assign_intervals(
            transactions,
            interval_minutes=interval_minutes,
        )

        # ==================================================
        # 4. MOUVEMENTS
        # ==================================================

        movements = calculate_movements(transactions)

        if movements.empty:
            raise ValueError(
                "Aucun mouvement n'a pu être calculé."
            )

        # ==================================================
        # 5. DATE DU CALCUL
        # ==================================================

        if calculation_date is None:
            system_dates = pd.to_datetime(
                financial_data["Date"],
                errors="coerce",
            ).dropna()

            if system_dates.empty:
                raise ValueError(
                    "Impossible de déterminer la date du calcul."
                )

            calculation_date = (
                system_dates.min().normalize().isoformat()
            )

        # ==================================================
        # 6. HISTORIQUE
        # ==================================================

        opening_positions = (
            self.history_engine.get_last_positions(
                calculation_date
            )
        )

        # ==================================================
        # 7. POSITIONS
        # ==================================================

        positions = calculate_positions(
            movements,
            opening_positions,
        )

        # ==================================================
        # 8. NORMALISATION DES DONNÉES SYSTÈME
        # ==================================================

        system = financial_data.copy()

        system["Date"] = pd.to_datetime(
            system["Date"],
            errors="coerce",
        )

        system["Devise"] = (
            system["Devise"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        def normalize_time(value):
            if hasattr(value, "strftime"):
                return value.strftime("%H:%M")

            text = str(value).strip()

            if len(text) >= 5:
                return text[:5]

            return text

        system["Time"] = system["Time"].apply(
            normalize_time
        )

        # ==================================================
        # 9. NOM DES COLONNES
        # ==================================================

        system = system.rename(
            columns={
                "Devise": "Devise Engagement",
                "Position": "Position système",
                "Prix Réévaluation": "Prix Réévaluation système",
                "CVC Position": "CVC Position",
            }
        )

        required_columns = [
            "Devise Engagement",
            "Time",
            "Position système",
            "Prix Réévaluation système",
            "CVC Position",
        ]

        missing = [
            column
            for column in required_columns
            if column not in system.columns
        ]

        if missing:
            raise ValueError(
                "Colonnes système absentes : "
                f"{missing}"
            )

        # ==================================================
        # 10. NORMALISATION DES POSITIONS
        # ==================================================

        positions["Devise Engagement"] = (
            positions["Devise Engagement"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        positions["Intervalle"] = (
            positions["Intervalle"]
            .astype(str)
            .str.strip()
            .str[:5]
        )

        # ==================================================
        # 11. RATTACHEMENT DES DONNÉES SYSTÈME
        # ==================================================

        system = system[
            required_columns
        ].drop_duplicates(
            subset=[
                "Devise Engagement",
                "Time",
            ],
            keep="last",
        )

        positions = positions.merge(
            system,
            left_on=[
                "Devise Engagement",
                "Intervalle",
            ],
            right_on=[
                "Devise Engagement",
                "Time",
            ],
            how="left",
        )

        # ==================================================
        # 12. PRIX DE REVIENT
        # ==================================================

        positions = (
            self.financial_engine
            .calculate_prix_de_revient(
                positions
            )
        )

        # ==================================================
        # 13. POSITION DE RÉÉVALUATION
        # ==================================================
        #
        # Le fichier Data fournit directement
        # "Prix Réévaluation".
        #
        # On ne fabrique PAS un faux cours.
        # Cette valeur est donc conservée comme
        # montant de position réévaluée.
        #

        positions["Position de réévaluation"] = (
            positions["Prix Réévaluation système"]
        )

        # ==================================================
        # 14. RÉSULTAT
        # ==================================================

        positions = (
            self.financial_engine
            .calculate_resultat(
                positions
            )
        )

        # ==================================================
        # 15. FONDS PROPRES
        # ==================================================

        if fonds_propres is None:
            raise ValueError(
                "Le montant des Fonds propres "
                "doit être renseigné."
            )

        if fonds_propres == 0:
            raise ValueError(
                "Les Fonds propres ne peuvent pas "
                "être égaux à zéro."
            )

        positions["Fonds propres"] = float(
            fonds_propres
        )

        # ==================================================
        # 16. RATIO RÉGLEMENTAIRE
        # ==================================================

        positions = (
            self.financial_engine
            .calculate_ratio_reglementaire(
                positions
            )
        )

        return positions