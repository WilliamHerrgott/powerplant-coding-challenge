import json
import math
import os
import re

class Payload():

    def __init__(self, jsonFile):
        # Gets all the data from the JSON into 3 variables:
        # One containing the load (amount of energy in MWh that need to be generated during one hour)
        # One containing all the prices for the different fuels
        # One containing the different info about the available powerplants

        if 'load' not in jsonFile:
            raise ValueError("The load is not specified.")
        elif 'fuels' not in jsonFile:
            raise ValueError("No fuels are specified.")
        elif 'powerplants' not in jsonFile:
            raise ValueError("No powerplants are specified.")
        else:
            self.__energyRequired = jsonFile.get('load')
            self.__fuels = jsonFile.get('fuels')
            
            self.__totalGenerated = 0

            # Removes the units between parenthesis
            for fuel in self.__fuels.fromkeys(self.__fuels):
                new_key = re.sub(r" ?\([^)]+\)", "", fuel)
                self.__fuels[new_key] = self.__fuels.pop(fuel)

            # Check if the sum of all the maximum amounts of power the powerplants can generate is superior to the load
            # Takes in account the percentage of wind and therefore the maximum energy windturbine can generate
            maxEnergyPossible = sum(plant.get('pmax') for plant in jsonFile.get('powerplants') if ((plant.get('type') == 'gasfired' or (plant.get('type') == 'turbojet'))))
            windMaximum = (sum(plant.get('pmax') for plant in jsonFile.get('powerplants') if plant.get('type') == 'windturbine')  * self.__fuels.get('wind')) / 100
            maxEnergyPossible += math.floor(windMaximum * 10) / 10
            
            if self.__energyRequired > maxEnergyPossible:
                raise ValueError("The wanted load is unachievable.")

            self.__powerplants = self.__meriteOrder(jsonFile.get('powerplants'))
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
            if (isinstance(self.__totalGenerated, float)):
                return round(self.__energyRequired - self.__totalGenerated, 1)
            else:
                return self.__energyRequired - self.__totalGenerated
        else:
            if i is not None and (i + 1) < len(self.__powerplants):
                # Checks if the pmax should be added or if we should reduce the amount added to adapt to the next powerplant
                if pmax + self.__totalGenerated + self.__powerplants[i + 1].get('pmin') > self.__energyRequired:
                    return pmax - self.__powerplants[i + 1].get('pmin')
            return pmax

    # Loops over the powerplants and appens dictionnary to the general list in order to jsonify it at the end
    def generatePower(self):
        # Param i is the number of iteration in the loop (it is used to know the next element)
        i = 0
        for plant in self.__powerplants:
            # The CO2 generated by the powerplant is also added
            plantResultDict = { 'name': plant.get('name'), 'p': 0, 'co2': 0 }

            if self.__totalGenerated < self.__energyRequired:
                if plant.get('type') == 'windturbine':
                    energy = (self.__fuels.get('wind') * plant.get('pmax')) / 100
                    # Multiplies number then divides by 10 to truncate to one decimal
                    energy = math.floor(energy * 10) / 10

                    # Display the number as int if it ends with .0
                    if int(energy) == energy and isinstance(energy, float):
                        self.__totalGenerated += int(energy)
                        plantResultDict.update(p = int(energy))
                    else:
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

        return json.dumps(self.__plantResultList)