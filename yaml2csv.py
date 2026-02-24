import logging
import yaml
import sys
import csv

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('yaml2csv')

yamlName = sys.argv[1]

assert yamlName.endswith(".yaml")
baseName = yamlName[:-5]

logger.info(f"Opening {yamlName}")
with open(yamlName, 'r') as fob:
    data = yaml.load(fob, Loader=yaml.FullLoader)

csvName = baseName + '.csv'

#Collect all entities, so that we can insert empty rows for them into the CSV if necessary
entities = {}
for scene in data:
    for eid in scene['entities']:
        if eid not in entities:
            fn = scene['entities'][eid]['friendly_name']
            entities[eid] = fn
            logger.debug(f"Found entity: {eid} ({fn})")
eids = list(entities.keys())
eids.sort()

logger.info(f"Will write to {csvName}")

with open(csvName, 'w', newline='') as fob:
    cw = csv.writer(fob, delimiter=',', quotechar='"')
    cw.writerow(['Scene ID', 'Scene Name', 'Entity ID', 'Entity Name', 'State', 'Color Mode', 'Color Temp', 'Color X', 'Color Y', 'Color R', 'Color G', 'Color B', 'Color CW', 'Color WW', 'Brightness'])

    #Sort scenes nicely
    data.sort(key=lambda x:x['name'])

    for scene in data:
        sid = scene['id']
        sceneName = scene['name']
        logger.debug(sceneName)

        for eid in eids:
            if eid in scene['entities']:
                ent = scene['entities'][eid]
            else:
                logger.warning(f"Entity {eid} wasn't in {sceneName}")
                ent = {'friendly_name': entities[eid], 'state':'off'}
            cm = ent.get('color_mode', '')
            brightness = ent.get('brightness', '')
            ct = ent.get('color_temp_kelvin', '')
            state = ent['state']
            fn = ent['friendly_name']

            if 'xy_color' in ent and ent['xy_color'] is not None:
                cx = ent['xy_color'][0]
                cy = ent['xy_color'][1]
            else:
                cx = cy = ''

            if 'rgbww_color' in ent and ent['rgbww_color'] is not None:
                cr = ent['rgbww_color'][0]
                cg = ent['rgbww_color'][1]
                cb = ent['rgbww_color'][2]
                cw1 = ent['rgbww_color'][3]
                cw2 = ent['rgbww_color'][4]
            else:
                cr = cg = cb = cw1 = cw2 = ''

            cw.writerow([sid, sceneName, eid, fn, state, cm, ct, cx, cy, cr, cg, cb, cw1, cw2, brightness])
