import json
import re

pathToPayloads = "payloads/"

# def chooseFuel(pptype, efficiency, pmax=0, pmin=0):
#     if pptype == 'gasfired':
#         price = fuels['gas'] / efficiency
#         return 'price per MWh = ' + str(price)
#     elif pptype == 'turbojet':
#         price = fuels['kerosine'] / efficiency
#         return 'price per MWh = ' + str(price)
#     elif pptype == 'windturbine':
#         price = fuels['wind'] * pmax / 100
#         return 'energy = ' + str(price)
#     else:
#         raise Exception("Only powerplants accepted are gasfired, turbojets and windturbines.")

# Sort the powerplants by merite order (wind, gas and kerosine)
def meriteOrder(powerplants):
    order = {'windturbine': 0,
             'gasfired': 1,
             'turbojet': 2}

    sortedPlants = sorted(powerplants, key=lambda x: order[x["type"]])
    return sortedPlants

def windturbines(energyGenerated, energyRequired, windPercentage, pmax):
        energy = windPercentage * pmax / 100
        if (energyGenerated + energy) > energyRequired:
            energyGenerated += (energyRequired - energyGenerated)
        else:
            energyGenerated += energy
        
        return energyGenerated

def generatePower(energyRequired, plants, fuels):
    energyGenerated = 0

    for plant in plants:
        if energyGenerated < energyRequired:
            if plant['type'] == 'windturbine':
                energyGenerated = windturbines(energyGenerated, energyRequired, fuels['wind'], plant['pmax'])
            elif plant['type'] == 'gasfired':
                pass
            elif plant['type'] == 'turbojet':
                pass
            else:
                raise Exception("Only powerplants accepted are gasfired, turbojets and windturbines.")
        else:
            return

def openFile():
    with open(pathToPayloads + 'payload1.json') as jsonFile:
        # Gets all the datas from the JSON into 3 variables:
        # One containing the load (mount of energy in MWh that need to be generated during one hour)
        # One containing all the prices for hte different fuels
        # One containing the different info about the available powerplants
        data = json.load(jsonFile)
        energyRequired = data['load']
        fuels = data['fuels']
        powerplants = data['powerplants']
        # Removes the units written in the parenthesis
        for fuel in fuels.fromkeys(fuels):
            new_key = re.sub(r" ?\([^)]+\)", "", fuel)
            fuels[new_key] = fuels.pop(fuel)

    sortedPlants = meriteOrder(powerplants)
    generatePower(energyRequired, sortedPlants, fuels)

if __name__ == "__main__":
    openFile()