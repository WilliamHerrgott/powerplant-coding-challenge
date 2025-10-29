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

    def process(self) -> list[PowerPerPlant]:
        if self.load > sum(plant.max_producible(self.fuels) for plant in self.powerplants):
            raise HTTPException(status_code=400, detail="The wanted load is unachievable.")

        remaining_load = self.load
        powered_plants = []
        plants = sorted(self.powerplants, key=lambda p: p.cost_per_mwh(self.fuels))
        for plant in plants:
            if remaining_load <= self.load:
                max_producible = plant.max_producible(self.fuels)
                power_to_produce = min(max_producible, remaining_load)
                if power_to_produce < plant.pmin:
                    power_to_produce = 0
                powered_plants.append(
                    PowerPerPlant(name=plant.name, p=power_to_produce)
                )
                remaining_load -= power_to_produce
            elif remaining_load <= 0:
                powered_plants.append(PowerPerPlant(name=plant.name, p=0))
        return powered_plants
