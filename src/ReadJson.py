import json
import re

with open('payload1.json') as jsonFile:
    data = json.load(jsonFile)
    load = data['load']
    fuels = data['fuels']
    powerplants = data['powerplants']

    for fuel in fuels.fromkeys(fuels):
        new_key = re.sub(r" ?\([^)]+\)", "", fuel)
        fuels[new_key] = fuels.pop(fuel)

    
    print (len(powerplants))