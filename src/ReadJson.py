import json
import re

# Sort the powerplants by merite order
def meriteOrder(powerplants, fuels):

    # Calculate the average efficiency of both fuels
    averageEfficiencyOfGas = sum(p['efficiency'] for p in powerplants if p['type'] == 'gasfired') / sum(x.get('type') == 'gasfired' for x in powerplants)
    averageEfficiencyOfKerosine = sum(p['efficiency'] for p in powerplants if p['type'] == 'turbojet') / sum(x.get('type') == 'turbojet' for x in powerplants)
    
    print (averageEfficiencyOfGas, averageEfficiencyOfKerosine)
    # Calculates the price per MWh with the average effiency to get the cheapest fuel
    pricePerMWhGas = fuels['gas'] / averageEfficiencyOfGas
    pricePerMWhKersosine = fuels['kerosine'] / averageEfficiencyOfKerosine

    print (pricePerMWhGas, pricePerMWhKersosine)
    # If there is wind, the windturbines comes first and second will be the fuel that costs the less
    # If there is no wind, the windturbines comes last and first will be the fuel that costs the less
    if fuels['wind'] > 0:
        order = { 'windturbine': 0, 'gasfired': 1, 'turbojet': 2 } if pricePerMWhGas < pricePerMWhKersosine else { 'windturbine': 0, 'turbojet': 1, 'gasfired': 2 }
    else:
        order = { 'gasfired': 0, 'turbojet': 1, 'windturbine': 2 } if pricePerMWhGas < pricePerMWhKersosine else { 'turbojet': 0, 'gasfired': 1, 'windturbine': 2 }

    print (order)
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
                if ((plant['pmin'] + totalGenerated) < energyRequired):
                    energy = addToTotalGenerated(totalGenerated, energyRequired, plant['pmax'])
                    totalGenerated += energy
                    plantResultDict.update(p = energy)

            elif plant['type'] == 'turbojet':
                energy = addToTotalGenerated(totalGenerated, energyRequired, plant['pmax'])
                totalGenerated += energy
                plantResultDict.update(p = energy)

            else:
                print ("Error: Only powerplants accepted are gasfired, turbojets and windturbines.")
                return 

        plantResultList.append(plantResultDict)
    return plantResultList

def openFile(payloadPath):
    with open(payloadPath) as jsonFile:
        # Gets all the datas from the JSON into 3 variables:
        # One containing the load (amount of energy in MWh that need to be generated during one hour)
        # One containing all the prices for the different fuels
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

    sortedPlants = meriteOrder(powerplants, fuels)
    plantList = generatePower(energyRequired, sortedPlants, fuels)
    print(json.dumps(plantList, indent=4))
    return json.dumps(plantList)

