from pathlib import Path
import pandas as pd


HISTORY_COLUMNS = [
    "Date",
    "Intervalle",
    "Devise",
    "Position",
]


class HistoryEngine:
    """
    Gestion de l'historique des positions FX.

    L'historique permet notamment de récupérer
    la dernière position connue d'une devise
    afin de l'utiliser comme position initiale.
    """

    def __init__(self, history_file: str | Path):
        self.history_file = Path(history_file)

    def load_history(self) -> pd.DataFrame:
        """
        Charge l'historique existant.

        Si aucun historique n'existe encore,
        un DataFrame vide est retourné.
        """

        if not self.history_file.exists():
            return pd.DataFrame(
                columns=HISTORY_COLUMNS
            )

        history = pd.read_excel(
            self.history_file
        )

        return history

    def save_history(
        self,
        positions: pd.DataFrame
    ) -> None:
        """
        Ajoute les positions calculées à l'historique.
        """

        history = self.load_history()

        required_columns = [
            "Date",
            "Intervalle",
            "Devise Engagement",
            "Position",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in positions.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Colonnes absentes : {missing_columns}"
            )

        new_history = positions[
            required_columns
        ].copy()

        new_history = new_history.rename(
            columns={
                "Devise Engagement": "Devise"
            }
        )

        combined = pd.concat(
            [history, new_history],
            ignore_index=True
        )

        self.history_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        combined.to_excel(
            self.history_file,
            index=False
        )

    def get_last_positions(
        self,
        date: str
    ) -> dict[str, float]:
        """
        Récupère la dernière position connue
        avant la date donnée.

        Retourne :

            {
                "EUR": position,
                "USD": position,
                ...
            }
        """

        history = self.load_history()

        if history.empty:
            return {}

        history["Date"] = pd.to_datetime(
            history["Date"]
        )

        target_date = pd.to_datetime(date)

        previous = history[
            history["Date"] < target_date
        ].copy()

        if previous.empty:
            return {}

        previous = previous.sort_values(
            by=["Date", "Intervalle"]
        )

        last_positions = {}

        for devise in previous["Devise"].unique():

            devise_history = previous[
                previous["Devise"] == devise
            ]

            last_row = devise_history.iloc[-1]

            last_positions[devise] = float(
                last_row["Position"]
            )

        return last_positions