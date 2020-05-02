import json
import re

class Payload():

    def __init__(self, payloadPath):
        with open(payloadPath) as jsonFile:
            # Gets all the datas from the JSON into 3 variables:
            # One containing the load (amount of energy in MWh that need to be generated during one hour)
            # One containing all the prices for the different fuels
            # One containing the different info about the available powerplants
            data = json.load(jsonFile)

            self.energyRequired = data.get('load')
            self.fuels = data.get('fuels')
            
            self.totalGenerated = 0

            # Removes the units between parenthesis
            for fuel in self.fuels.fromkeys(self.fuels):
                new_key = re.sub(r" ?\([^)]+\)", "", fuel)
                self.fuels[new_key] = self.fuels.pop(fuel)

            # Check if the sum of all the maximum amounts of power the powerplants can generate is superior to the load
            # Takes in account the percentage of wind and therefore the maximum energy windturbine can generate
            maxEnergyPossible = sum(plant.get('pmax') for plant in data.get('powerplants') if ((plant.get('type') == 'gasfired' or (plant.get('type') == 'turbojet'))))
            maxEnergyPossible += (sum(plant.get('pmax') for plant in data.get('powerplants') if plant.get('type') == 'windturbine')  * self.fuels.get('wind')) // 100
            
            if self.energyRequired > maxEnergyPossible:
                print ("Error: The wanted load is unachievable.")
                return

            self.powerplants = self.meriteOrder(data.get('powerplants'))
            self.plantResultList = list()
        

    def meriteOrder(self, powerplants):
        # Calculate the average efficiency of both fuels
        averageEfficiencyOfGas = sum(p.get('efficiency') for p in powerplants if p.get('type') == 'gasfired') / sum(x.get('type') == 'gasfired' for x in powerplants)
        averageEfficiencyOfKerosine = sum(p.get('efficiency') for p in powerplants if p.get('type') == 'turbojet') / sum(x.get('type') == 'turbojet' for x in powerplants)
        
        # Calculates the price per MWh with the average effiency to get the cheapest fuel
        pricePerMWhGas = self.fuels.get('gas') / averageEfficiencyOfGas
        pricePerMWhKersosine = self.fuels.get('kerosine') / averageEfficiencyOfKerosine

        # If there is wind, the windturbines comes first and second will be the fuel that costs the less
        # If there is no wind, the windturbines comes last and first will be the fuel that costs the less
        if self.fuels.get('wind') > 0:
            order = { 'windturbine': 0, 'gasfired': 1, 'turbojet': 2 } if pricePerMWhGas < pricePerMWhKersosine else { 'windturbine': 0, 'turbojet': 1, 'gasfired': 2 }
        else:
            order = { 'gasfired': 0, 'turbojet': 1, 'windturbine': 2 } if pricePerMWhGas < pricePerMWhKersosine else { 'turbojet': 0, 'gasfired': 1, 'windturbine': 2 }

        return sorted(powerplants, key=lambda x: order[x["type"]])

    # Checks if the total already generated + the pmax doesnt exceed the energy required (load)
    # If it doesnt, returns the pmax of the powerplant
    # Otherwise, returns the energy required - total already generated, to have the remaining energy needed
    def addToTotalGenerated(self, pmax):
        if (self.totalGenerated + pmax) > self.energyRequired:
            return self.energyRequired - self.totalGenerated
        else:
            return pmax

    def generatePower(self):
        for plant in self.powerplants:
            plantResultDict = { 'name': plant.get('name'), 'p': 0 }

            if self.totalGenerated < self.energyRequired:
                if plant.get('type') == 'windturbine':
                    # Double division sign is used to truncate result, so we avoid doubles
                    energy = self.fuels.get('wind') * plant.get('pmax') // 100
                    self.totalGenerated += energy
                    plantResultDict.update(p = energy)

                elif plant.get('type') == 'gasfired':
                    if ((plant.get('pmin') + self.totalGenerated) < self.energyRequired):
                        energy = self.addToTotalGenerated(plant.get('pmax'))
                        self.totalGenerated += energy
                        plantResultDict.update(p = energy)

                elif plant.get('type') == 'turbojet':
                    energy = self.addToTotalGenerated(plant.get('pmax'))
                    self.totalGenerated += energy
                    plantResultDict.update(p = energy)

                else:
                    print ("Error: Only powerplants accepted are gasfired, turbojets and windturbines.")
                    return 

            self.plantResultList.append(plantResultDict)

        return json.dumps(self.plantResultList)