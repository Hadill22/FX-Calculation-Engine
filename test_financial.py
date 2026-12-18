import pandas as pd

from app.financial_calculation_engine import (
    FinancialCalculationEngine
)


engine = FinancialCalculationEngine()


data = pd.DataFrame({
    "Position": [1_000_000.0],
    "CVC Position": [900_000.0],
    "Cours de réévaluation": [1.10],
    "Fonds propres": [5_000_000.0],
    "Montant": [100_000.0],
})


print("================================")
print("TEST FINANCIAL ENGINE")
print("================================")


# 1. Prix de revient
result = engine.calculate_prix_de_revient(data)

print("\n1. Prix de revient")
print(result[
    [
        "CVC Position",
        "Prix de revient"
    ]
].to_string(index=False))


# 2. Position de réévaluation
result = engine.calculate_position_reevaluation(result)

print("\n2. Position de réévaluation")
print(result[
    [
        "Position",
        "Cours de réévaluation",
        "Position de réévaluation"
    ]
].to_string(index=False))


# 3. Résultat
result = engine.calculate_resultat(result)

print("\n3. Résultat")
print(result[
    [
        "Position de réévaluation",
        "Prix de revient",
        "Résultat"
    ]
].to_string(index=False))


# 4. Ratio réglementaire
result = engine.calculate_ratio_reglementaire(result)

print("\n4. Ratio réglementaire")
print(result[
    [
        "Position de réévaluation",
        "Fonds propres",
        "Ratio réglementaire"
    ]
].to_string(index=False))


print("\n================================")
print("FINANCIAL ENGINE OK")
print("================================")