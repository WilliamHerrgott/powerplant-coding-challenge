import json
import re

def chooseFuel(pptype, efficiency, pmax=0, pmin=0):
    if pptype == 'gasfired':
        price = fuels['gas'] / efficiency
        return 'price per MWh = ' + str(price)
    elif pptype == 'turbojet':
        price = fuels['kerosine'] / efficiency
        return 'price per MWh = ' + str(price)
    elif pptype == 'windturbine':
        price = fuels['wind'] * pmax / 100
        return 'energy = ' + str(price)
    else:
        raise Exception("Only powerplants accepted are gasfired, turbojets and windturbines.")

pathToPayloads = "../payloads/"

with open(pathToPayloads + 'payload1.json') as jsonFile:
    # Gets all the datas from the JSON into 3 variables:
    # One containing the load (mount of energy in MWh that need to be generated during one hour)
    # One containing all the prices for hte different fuels
    # One containing the different info about the available powerplants
    data = json.load(jsonFile)
    load = data['load']
    fuels = data['fuels']
    powerplants = data['powerplants']

    # Removes the units written in the parenthesis
    for fuel in fuels.fromkeys(fuels):
        new_key = re.sub(r" ?\([^)]+\)", "", fuel)
        fuels[new_key] = fuels.pop(fuel)

for powerplant in powerplants:
    print(chooseFuel(powerplant['type'], powerplant['efficiency'], powerplant['pmax']))
    