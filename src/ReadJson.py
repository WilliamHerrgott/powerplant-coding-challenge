import json
import re

# def gasfired():
#     return 'gas'

# def turbojet():
#     return 'kerosine'

# def windturbine():
#     return 'wind'

# def indirect(pptype, efficiency):
#         switcher = { 'gasfired': gasfired,
#                      'turbojet': turbojet,
#                      'windturbine': windturbine
#                    }
#         func = switcher.get(pptype, lambda: 'Invalid')
#         return func()

def chooseFuel(pptype, efficiency, pmax=0, pmin=0):
    if pptype == 'gasfired':
        return 'gas'
    elif pptype == 'turbojet':
        return 'kerosine'
    elif pptype == 'windturbine':
        return 'wind'
    else:
        raise Exception("Only powerplants accepted are gasfired, turbojets and windturbines.")

pathToPayloads = "../payloads/"

with open(pathToPayloads + 'payload1.json') as jsonFile:
    data = json.load(jsonFile)
    load = data['load']
    fuels = data['fuels']
    powerplants = data['powerplants']

    for fuel in fuels.fromkeys(fuels):
        new_key = re.sub(r" ?\([^)]+\)", "", fuel)
        fuels[new_key] = fuels.pop(fuel)

for powerplant in powerplants:
    print(chooseFuel(powerplant['type'], powerplant['efficiency']))
    