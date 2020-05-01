import json
import re

pathToPayloads = "payloads/"

# Sort the powerplants by merite order (wind, gas and kerosine)
def meriteOrder(powerplants):
    order = { 'windturbine': 0, 'gasfired': 1, 'turbojet': 2 }

    sortedPlants = sorted(powerplants, key=lambda x: order[x["type"]])
    return sortedPlants

# Checks if the total already generated + the pmax doesnt exceed the energy required (load)
# If it doesnt, returns the pmax of the powerplant
# Otherwise, returns the energy required - total already generated, to have the remaining energy needed
def addToTotalGenerated(totalGenerated, energyRequired, pmax):
    if (totalGenerated + pmax) > energyRequired:
        return energyRequired - totalGenerated
    else:
        return pmax

def generatePower(energyRequired, plants, fuels):
    plantResultList = list()
    totalGenerated = 0

    for plant in plants:
        plantResultDict = { 'name': plant['name'], 'p': 0 }

        if totalGenerated < energyRequired:
            if plant['type'] == 'windturbine':
                # Double division sign is used to truncate result, so we avoid doubles
                energy = fuels['wind'] * plant['pmax'] // 100
                totalGenerated = totalGenerated + energy
                plantResultDict.update(p = energy)

            elif plant['type'] == 'gasfired':
                # priceForOneMWh = fuels['gas'] / plant['efficiency']
                if ((plant['pmin'] + totalGenerated) < energyRequired):
                    energy = addToTotalGenerated(totalGenerated, energyRequired, plant['pmax'])
                    totalGenerated += energy
                    plantResultDict.update(p = energy)

            elif plant['type'] == 'turbojet':
                # priceForOneMWh = fuels['kerosine'] / plant['efficiency']
                energy = addToTotalGenerated(totalGenerated, energyRequired, plant['pmax'])
                totalGenerated += energy
                plantResultDict.update(p = energy)

            else:
                print ("Error: Only powerplants accepted are gasfired, turbojets and windturbines.")
                return 

        plantResultList.append(plantResultDict)
    return json.dumps(plantResultList)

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

        # Check if the sum of all the maximum amounts of power the powerplants can generate is superior to the load
        if energyRequired > sum(plant['pmax'] for plant in powerplants):
            print ("Error: The wanted load is unachievable.")
            return

        # Removes the units written in the parenthesis
        for fuel in fuels.fromkeys(fuels):
            new_key = re.sub(r" ?\([^)]+\)", "", fuel)
            fuels[new_key] = fuels.pop(fuel)

    sortedPlants = meriteOrder(powerplants)
    generatePower(energyRequired, sortedPlants, fuels)

openFile()