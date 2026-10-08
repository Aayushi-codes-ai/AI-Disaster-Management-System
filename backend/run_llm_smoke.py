from app.agents.coordinator import CoordinatorAgent
from app.agents.rescue import RescueAgent
from app.agents.medical import MedicalAgent
from app.agents.route import RouteAgent
from app.agents.weather import WeatherAgent
from app.agents.llm.factory import create_llm_provider


incident = {
    "incident_id": 101,
    "incident_type": "FLOOD",
    "title": "School flooding",
    "severity": "CRITICAL",
    "description": "Twenty people are trapped inside a school.",
    "location": {
        "location_text": "Government School",
        "latitude": 22.7196,
        "longitude": 75.8577,
    },
    "status": "ACTIVE",
}

llm = create_llm_provider()

print("\n=== COORDINATOR ===")
print(CoordinatorAgent(llm).run(incident).model_dump())

print("\n=== RESCUE ===")
print(RescueAgent(llm).run(incident).model_dump())

print("\n=== MEDICAL ===")
print(MedicalAgent(llm).run(incident).model_dump())

print("\n=== ROUTE ===")
print(RouteAgent(llm).run(incident).model_dump())

print("\n=== WEATHER ===")
print(WeatherAgent(llm).run(incident).model_dump())

print("\n=== ALL AGENTS PASSED ===")