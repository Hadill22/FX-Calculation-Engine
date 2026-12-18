import pandas as pd

from app.position_engine import calculate_positions


movements = pd.DataFrame({
    "Intervalle": [
        "08:30",
        "09:00",
        "09:30",
        "08:30",
        "09:00",
    ],
    "Devise Engagement": [
        "EUR",
        "EUR",
        "EUR",
        "USD",
        "USD",
    ],
    "Mouvement": [
        100000,
        -25000,
        50000,
        500000,
        -100000,
    ],
})


opening_positions = {
    "EUR": 1000000,
    "USD": 2000000,
}


result = calculate_positions(
    movements,
    opening_positions,
)


print("================================")
print("POSITION ENGINE OK")
print("================================")

print(
    result.to_string(index=False)
)