import pandas as pd


class SystemDataEngine:
    """
    Moteur de rapprochement entre les positions calculées
    et les données copiées depuis le système bancaire.
    """

    def __init__(self, system_data: pd.DataFrame):
        self.system_data = system_data.copy()

        required_columns = [
            "Date",
            "Devise",
            "Position",
            "Prix Réévaluation",
            "CVC Position",
            "Time",
        ]

        missing = [
            col
            for col in required_columns
            if col not in self.system_data.columns
        ]

        if missing:
            raise ValueError(
                f"Colonnes système manquantes : {missing}"
            )

        self.system_data["Date"] = pd.to_datetime(
            self.system_data["Date"],
            errors="coerce"
        )

        self.system_data["Devise"] = (
            self.system_data["Devise"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        self.system_data["Time"] = (
            self.system_data["Time"]
            .astype(str)
            .str.strip()
        )

    def get_system_data(
        self,
        calculation_date,
        time,
        devise,
    ):
        """
        Retourne les données système correspondant à :
        Date + Heure + Devise.
        """

        date = pd.to_datetime(calculation_date).normalize()

        devise = str(devise).strip().upper()
        time = str(time).strip()

        result = self.system_data[
            (self.system_data["Date"].dt.normalize() == date)
            & (self.system_data["Time"] == time)
            & (self.system_data["Devise"] == devise)
        ].copy()

        if result.empty:
            return None

        if len(result) > 1:
            raise ValueError(
                f"Plusieurs données système trouvées pour "
                f"{date.date()} {time} {devise}."
            )

        row = result.iloc[0]

        return {
            "Position système": row["Position"],
            "Prix Réévaluation": row["Prix Réévaluation"],
            "CVC Position": row["CVC Position"],
        }