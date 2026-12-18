import pandas as pd


def assign_intervals(
    df: pd.DataFrame,
    interval_minutes: int = 30
) -> pd.DataFrame:
    """
    Associe chaque transaction au prochain point de calcul.

    Exemple avec 30 minutes :

        08:00:00 -> 08:30
        08:15:30 -> 08:30
        08:29:59 -> 08:30

        08:30:00 -> 09:00
        08:32:15 -> 09:00
        08:59:59 -> 09:00

    L'intervalle est paramétrable.
    """

    if not isinstance(interval_minutes, int):
        raise TypeError(
            "interval_minutes doit être un entier."
        )

    if interval_minutes <= 0:
        raise ValueError(
            "L'intervalle doit être supérieur à 0 minute."
        )

    result = df.copy()

    # Conversion de Impact en heure
    impact_time = pd.to_datetime(
        result["Impact"].astype(str),
        format="%H:%M:%S",
        errors="coerce"
    )

    invalid_count = impact_time.isna().sum()

    if invalid_count > 0:
        raise ValueError(
            f"{invalid_count} valeur(s) Impact "
            f"ne peuvent pas être converties en heure."
        )

    # Heure originale
    result["Impact"] = impact_time.dt.strftime("%H:%M:%S")

    # Point de départ de l'intervalle
    interval_start = impact_time.dt.floor(
        f"{interval_minutes}min"
    )

    # IMPORTANT :
    # On prend TOUJOURS le point suivant.
    #
    # 08:00 -> 08:30
    # 08:30 -> 09:00
    # 09:00 -> 09:30

    next_interval = (
        interval_start
        + pd.Timedelta(minutes=interval_minutes)
    )

    result["Intervalle"] = next_interval.dt.strftime(
        "%H:%M"
    )

    return result