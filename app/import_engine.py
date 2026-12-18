from pathlib import Path
import pandas as pd


REQUIRED_TRANSACTION_COLUMNS = [
    "Impact",
    "Devise Engagement",
    "Montant",
]


REQUIRED_SYSTEM_COLUMNS = [
    "Date",
    "Devise",
    "Position",
    "Prix Réévaluation",
    "CVC Position",
    "Time",
]


def _clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Nettoie les noms de colonnes Excel.
    """
    df = df.copy()

    df.columns = (
        df.columns
        .astype(str)
        .str.replace("\xa0", " ", regex=False)
        .str.strip()
    )

    return df


def load_transactions(file_path: str | Path) -> pd.DataFrame:
    """
    Charge les transactions depuis la feuille Transactions.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {file_path}"
        )

    df = pd.read_excel(
        file_path,
        sheet_name="Transactions"
    )

    df = _clean_columns(df)

    missing_columns = [
        column
        for column in REQUIRED_TRANSACTION_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Colonnes transactions manquantes : {missing_columns}"
        )

    df = df[
        df["Impact"].notna()
        & df["Devise Engagement"].notna()
        & df["Montant"].notna()
    ].copy()

    df["Montant"] = pd.to_numeric(
        df["Montant"],
        errors="coerce"
    )

    df = df[df["Montant"].notna()].copy()

    return df


def load_system_data(file_path: str | Path) -> pd.DataFrame:
    """
    Charge les données copiées depuis le système bancaire
    dans la feuille Data du fichier Excel.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {file_path}"
        )

    df = pd.read_excel(
        file_path,
        sheet_name="Data"
    )

    df = _clean_columns(df)

    # Normalisation de certains noms provenant
    # des espaces insécables Excel.
    rename_map = {
        "Devise": "Devise",
        "Time": "Time",
        "Prix Réévaluation": "Prix Réévaluation",
        "CVC Position": "CVC Position",
    }

    df = df.rename(columns=rename_map)

    missing_columns = [
        column
        for column in REQUIRED_SYSTEM_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Colonnes système manquantes : {missing_columns}"
        )

    # Garder uniquement les lignes exploitables.
    df = df[
        df["Date"].notna()
        & df["Devise"].notna()
        & df["Time"].notna()
    ].copy()

    # Conversion de la date.
    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    # Conversion des valeurs numériques.
    numeric_columns = [
        "Position",
        "Prix Réévaluation",
        "CVC Position",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Supprimer les lignes sans données numériques
    # nécessaires.
    df = df[
        df["Date"].notna()
        & df["Position"].notna()
        & df["Prix Réévaluation"].notna()
        & df["CVC Position"].notna()
    ].copy()

    return df