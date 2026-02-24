import logging
import yaml
import sys
import csv

MODE = 'rewrite'

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('csv2yaml')

csvName = sys.argv[1]

assert csvName.endswith(".csv")
baseName = csvName[:-4]
yamlName = baseName + '.yaml'
logger.info(f"Will write to {yamlName}")

data = []

if MODE == 'alter':
    with open(yamlName, 'r') as fob:
        data = yaml.load(fob, Loader=yaml.FullLoader)

logger.info(f"Opening {csvName}")
with open(csvName, 'r') as fob:
    rdr = csv.reader(fob, delimiter=',', quotechar='"')
    for row in rdr:
        #['Scene ID', 'Scene Name', 'Entity ID', 'Entity Name', 'State', 'Color Mode', 'Color Temp', 'Color X', 'Color Y', 'Brightness'])
        if row[0] == 'Scene ID':
            continue #Skip header

        sid = int(row[0])
        sname = row[1]
        scene = next((x for x in data if x["id"] == str(sid)), None)
        if scene is None:
            if MODE == 'rewrite':
                scene = {'id':str(sid), 'name':sname, 'entities':{}}
                data.append(scene)
            elif MODE == 'alter':
                logger.warning(f"Scene {sid} ({sname}) not found in YAML file.")
                continue

        ents = scene['entities']
        eid = row[2]

        if MODE == 'rewrite':
            edict = {}
        elif MODE == 'alter':
            edict = ents[eid]

        if MODE == 'rewrite':
            edict['friendly_name'] = row[3]

        edict['state'] = row[4]
        if edict['state'] == 'on':
            edict['color_mode'] = row[5]
            try:
                edict['color_temp_kelvin'] = int(row[6])
            except ValueError:
                pass
            try:
                edict['xy_color'] = [ round(float(row[7]), 3), round(float(row[8]), 3) ]
            except ValueError:
                pass
            try:
                edict['rgbww_color'] = [ int(row[9]), int(row[10]), int(row[11]), int(row[12]), int(row[13]) ]
            except ValueError:
                pass


            edict['brightness'] = int(row[14])

        if MODE == 'rewrite':
            ents[eid] = edict

#print(yaml.dump(data, sort_keys=False))

with open(yamlName, 'w') as fob:
    yaml.dump(data, fob, sort_keys=False)

