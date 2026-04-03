import pytest
import json
from fastapi.testclient import TestClient

from src.main import app


class TestProductionPlanAPI:
    def setup_method(self):
        self.client = TestClient(app)

    def load_json_file(self, filepath):
        with open(filepath, "r") as f:
            return json.load(f)

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "payload_file, expected_result_file",
        [
            ("payload1.json", "expected1.json"),
            ("payload2.json", "expected2.json"),
            ("payload3.json", "expected3.json"),
        ],
    )
    async def test_production_plan_success(self, payload_file, expected_result_file):
        payload = self.load_json_file(f"tests/payloads/{payload_file}")
        expected = self.load_json_file(f"tests/payloads/{expected_result_file}")
        response = self.client.post("/productionplan", json=payload)

        assert response.status_code == 200
        assert response.json() == expected

        total_production = sum(plant["p"] for plant in response.json())
        assert (
            abs(total_production - payload["load"]) < 0.01
        )  # Allow small floating point differences

    @pytest.mark.asyncio
    async def test_production_plan_load_too_high(self):
        payload = self.load_json_file("tests/payloads/payload1.json")
        payload["load"] = 10000  # Set load to an unachievable value
        response = self.client.post("/productionplan", json=payload)

        assert response.status_code == 400

        error_data = response.json()
        assert "detail" in error_data
        assert "unachievable" in error_data["detail"].lower()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("key", ["load", "fuels", "powerplants"])
    async def test_production_plan_missing_keys(self, key):
        payload = self.load_json_file("tests/payloads/payload1.json")
        del payload[key]

        response = self.client.post("/productionplan", json=payload)
        assert response.status_code == 422
