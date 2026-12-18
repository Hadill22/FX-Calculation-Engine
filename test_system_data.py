from app.import_engine import load_system_data
from app.system_data_engine import SystemDataEngine


FILE = "data/Hadil Spot(5).xlsx"

system_data = load_system_data(FILE)

engine = SystemDataEngine(system_data)

result = engine.get_system_data(
    calculation_date="2026-07-23",
    time="08:00:00",
    devise="EUR",
)

print("SYSTEM DATA ENGINE OK")
print(result)