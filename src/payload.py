import json
import os
import re

class Payload():

    def __init__(self, payloadPath):
        with open(payloadPath) as jsonFile:
            # Gets all the datas from the JSON into 3 variables:
            # One containing the load (amount of energy in MWh that need to be generated during one hour)
            # One containing all the prices for the different fuels
            # One containing the different info about the available powerplants
            data = json.load(jsonFile)

            self.__energyRequired = data.get('load')
            self.__fuels = data.get('fuels')
            
            self.__totalGenerated = 0

            # Removes the units between parenthesis
            for fuel in self.__fuels.fromkeys(self.__fuels):
                new_key = re.sub(r" ?\([^)]+\)", "", fuel)
                self.__fuels[new_key] = self.__fuels.pop(fuel)

            # Check if the sum of all the maximum amounts of power the powerplants can generate is superior to the load
            # Takes in account the percentage of wind and therefore the maximum energy windturbine can generate
            maxEnergyPossible = sum(plant.get('pmax') for plant in data.get('powerplants') if ((plant.get('type') == 'gasfired' or (plant.get('type') == 'turbojet'))))
            maxEnergyPossible += (sum(plant.get('pmax') for plant in data.get('powerplants') if plant.get('type') == 'windturbine')  * self.__fuels.get('wind')) // 100
            
            if self.__energyRequired > maxEnergyPossible:
                print ("Error: The wanted load is unachievable.")
                return

            self.__powerplants = self.__meriteOrder(data.get('powerplants'))
            self.__plantResultList = list()
        
    # Sort the powerplants by merite order
    def __meriteOrder(self, powerplants):
        # Calculate the average efficiency of both fuels
        averageEfficiencyOfGas = sum(p.get('efficiency') for p in powerplants if p.get('type') == 'gasfired') / sum(x.get('type') == 'gasfired' for x in powerplants)
        averageEfficiencyOfKerosine = sum(p.get('efficiency') for p in powerplants if p.get('type') == 'turbojet') / sum(x.get('type') == 'turbojet' for x in powerplants)
        
        # Calculates the price per MWh with the average effiency to get the cheapest fuel
        # Adds the price for CO2 in the gas calcul
        pricePerMWhGas = (self.__fuels.get('gas') / averageEfficiencyOfGas) + (self.__fuels.get('co2') * 0.3)
        pricePerMWhKersosine = self.__fuels.get('kerosine') / averageEfficiencyOfKerosine

        # If there is wind, the windturbines comes first and second will be the fuel that costs the less
        # If there is no wind, the windturbines comes last and first will be the fuel that costs the less
        if self.__fuels.get('wind') > 0:
            order = { 'windturbine': 0, 'gasfired': 1, 'turbojet': 2 } if pricePerMWhGas < pricePerMWhKersosine else { 'windturbine': 0, 'turbojet': 1, 'gasfired': 2 }
        else:
            order = { 'gasfired': 0, 'turbojet': 1, 'windturbine': 2 } if pricePerMWhGas < pricePerMWhKersosine else { 'turbojet': 0, 'gasfired': 1, 'windturbine': 2 }

        try:
            return sorted(powerplants, key=lambda x: order[x["type"]])
        except: 
            raise ValueError("Only turbojet, gasfired and windturbines powerplants are accepted")

    # Checks if the total already generated + the pmax doesnt exceed the energy required (load)
    # If it doesnt, returns the pmax of the powerplant
    # Otherwise, returns the energy required - total already generated, to have the remaining energy needed
    # Param i is none by default, it is only used in the case of gas powerplants
    def __addToTotalGenerated(self, pmax, i=None):
        if (self.__totalGenerated + pmax) > self.__energyRequired:
            return self.__energyRequired - self.__totalGenerated
        else:
            if i is not None and (i + 1) < len(self.__powerplants):
                # Checks if the pmax should be added or if we should reduce the amount added to adapt to the next powerplant
                if pmax + self.__totalGenerated + self.__powerplants[i + 1].get('pmin') > self.__energyRequired:
                    return pmax - self.__powerplants[i + 1].get('pmin')
            return pmax

    def generatePower(self):
        # Param i is the number of iteration in the loop (it is used to know the next element)
        i = 0
        for plant in self.__powerplants:
            plantResultDict = { 'name': plant.get('name'), 'p': 0, 'co2': 0 }

            if self.__totalGenerated < self.__energyRequired:
                if plant.get('type') == 'windturbine':
                    # Double division sign is used to truncate result, so we avoid doubles
                    energy = (self.__fuels.get('wind') * plant.get('pmax')) // 100
                    self.__totalGenerated += energy
                    plantResultDict.update(p = energy)

                elif plant.get('type') == 'gasfired':
                    if ((plant.get('pmin') + self.__totalGenerated) < self.__energyRequired):
                        energy = self.__addToTotalGenerated(plant.get('pmax'), i)
                        self.__totalGenerated += energy
                        plantResultDict.update(p = energy)
                        plantResultDict.update(co2 = round(energy * 0.3))

                elif plant.get('type') == 'turbojet':
                    energy = self.__addToTotalGenerated(plant.get('pmax'))
                    self.__totalGenerated += energy
                    plantResultDict.update(p = energy)

                

            self.__plantResultList.append(plantResultDict)
            i += 1

        if not os.path.exists('result'):
            os.makedirs('result')

        with open('result/data.json', 'w', encoding='utf-8') as f:
            json.dump(self.__plantResultList, f, ensure_ascii=False, indent=4)