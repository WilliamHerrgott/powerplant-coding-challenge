from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, Field, NonNegativeFloat, NonNegativeInt


class PowerPerPlant(BaseModel):
    name: str
    p: NonNegativeFloat


class Fuel(BaseModel):
    gas: NonNegativeFloat = Field(alias="gas(euro/MWh)")
    kerosine: NonNegativeFloat = Field(alias="kerosine(euro/MWh)")
    co2: NonNegativeFloat = Field(alias="co2(euro/ton)")
    wind: NonNegativeInt = Field(alias="wind(%)")


class Powerplant(BaseModel):
    name: str
    type: Literal["gasfired", "turbojet", "windturbine"]
    efficiency: NonNegativeFloat
    pmin: NonNegativeInt
    pmax: NonNegativeInt

    def cost_per_mwh(self, fuel: Fuel) -> float:
        if self.type == "gasfired":
            return (fuel.gas / self.efficiency) + (fuel.co2 * 0.3)
        elif self.type == "turbojet":
            return fuel.kerosine / self.efficiency
        elif self.type == "windturbine":
            return 0.0
        else:
            raise ValueError(
                "Only turbojet, gasfired and windturbines powerplants are accepted"
            )

    def max_producible(self, fuel: Fuel) -> float:
        if self.type == "windturbine":
            return round((fuel.wind / 100) * self.pmax, 2)
        else:
            return self.pmax


class Payload(BaseModel):
    load: NonNegativeInt
    fuels: Fuel
    powerplants: list[Powerplant]

    def _sorted_plants(self) -> list[Powerplant]:
        """Return plants sorted by cost then by -max_producible (prefer bigger units)."""
        return sorted(
            self.powerplants,
            key=lambda p: (p.cost_per_mwh(self.fuels), -p.max_producible(self.fuels)),
        )

    def _effective_pmin(self, plant: Powerplant) -> float:
        return 0.0 if plant.type == "windturbine" else float(plant.pmin)

    def _sum_max_remaining(self, plants: list[Powerplant], start: int) -> float:
        return sum(p.max_producible(self.fuels) for p in plants[start:])

    def _free_capacity_from_assignments(
        self, assignments: list[dict], need: float
    ) -> float:
        """Try to free up to `need` MWh from previous assignments by reducing
        them down to their effective_pmin. Modifies `assignments` in place and
        returns the amount actually freed.
        """
        freed = 0.0
        need_left = need
        for prev in reversed(assignments):
            prev_plant = prev["plant"]
            prev_pmin = self._effective_pmin(prev_plant)
            reducible = max(0.0, float(prev["p"]) - prev_pmin)
            if reducible <= 0:
                continue
            take = min(reducible, need_left)
            prev["p"] = float(prev["p"]) - take
            freed += take
            need_left -= take
            if need_left <= 0:
                break
        return freed

    def process(self) -> list[PowerPerPlant]:
        if self.load > sum(
            plant.max_producible(self.fuels) for plant in self.powerplants
        ):
            raise HTTPException(
                status_code=400, detail="The wanted load is unachievable."
            )

        remaining_load = float(self.load)
        plants = self._sorted_plants()
        assignments: list[dict] = []

        for idx, plant in enumerate(plants):
            max_producible = plant.max_producible(self.fuels)
            eff_pmin = self._effective_pmin(plant)

            if remaining_load <= 0:
                assignments.append({"plant": plant, "p": 0.0})
                continue

            if (possible := min(max_producible, remaining_load)) >= eff_pmin:
                power = float(possible)
            else:
                if remaining_load <= self._sum_max_remaining(plants, idx + 1):
                    power = 0.0
                else:
                    need = eff_pmin - remaining_load
                    freed = self._free_capacity_from_assignments(assignments, need)
                    remaining_load += freed
                    if freed >= need:
                        power = float(min(max_producible, remaining_load))
                        if power < eff_pmin:
                            power = float(eff_pmin)
                    else:
                        # couldn't free enough; assign pmin or as much as possible
                        power = float(
                            eff_pmin if max_producible >= eff_pmin else max_producible
                        )

            assigned = float(power)
            assignments.append({"plant": plant, "p": assigned})
            remaining_load -= assigned

        return [PowerPerPlant(name=a["plant"].name, p=a["p"]) for a in assignments]
