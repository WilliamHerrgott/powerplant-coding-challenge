import json
import re

pathToPayloads = "payloads/"

# Sort the powerplants by merite order (wind, gas and kerosine)
def meriteOrder(powerplants):
    order = {'windturbine': 0,
             'gasfired': 1,
             'turbojet': 2}

    sortedPlants = sorted(powerplants, key=lambda x: order[x["type"]])
    return sortedPlants

def generatePower(energyRequired, plants, fuels):
    totalGenerated = 0
    print(energyRequired)

    for plant in plants:
        if totalGenerated < energyRequired:
            if plant['type'] == 'windturbine':
                # Double division sign is used to truncate result, so we avoid doubles
                energy = fuels['wind'] * plant['pmax'] // 100
                totalGenerated = totalGenerated + energy

            elif plant['type'] == 'gasfired':
                # priceForOneMWh = fuels['gas'] / plant['efficiency']
                if ((plant['pmin'] + totalGenerated) < energyRequired):
                    if (totalGenerated + plant['pmax']) > energyRequired:
                        totalGenerated += energyRequired - totalGenerated
                    else:
                        totalGenerated = totalGenerated + plant['pmax']

            elif plant['type'] == 'turbojet':
                # priceForOneMWh = fuels['kerosine'] / plant['efficiency']
                if (totalGenerated + plant['pmax']) > energyRequired:
                    totalGenerated += energyRequired - totalGenerated
                else:
                    totalGenerated = totalGenerated + plant['pmax']

            else:
                raise Exception("Only powerplants accepted are gasfired, turbojets and windturbines.")
            
            print(totalGenerated)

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