"""Cree Meca/MK1/Spacers_PA12.3mf a partir de Meca/MK1/Spacers.3mf avec des reglages adaptes au PA12-CF.

- Profil filament PA12-CF (index 1 des tableaux filament_*) : debit max, temperature, ventilation.
- Supports d'axe X (objets 4 et 5, plateau "SupportsX") : reglages par objet (couches, parois,
  remplissage, vitesses). Les autres plateaux (PLA) ne sont pas modifies.
"""
import json
import os
import re
import zipfile

MECA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Meca', 'MK1')
SRC = os.path.join(MECA, 'Spacers.3mf')
DST = os.path.join(MECA, 'Spacers_PA12.3mf')
PA = 1  # index du PA12-CF dans les tableaux filament

FILAMENT = {
    'filament_max_volumetric_speed': '12',
    'nozzle_temperature': '280',
    'nozzle_temperature_initial_layer': '280',
    'fan_min_speed': '0',
    'fan_max_speed': '15',
    # Extraction d'air coupee pendant l'impression : garde l'enceinte chaude (anti-warping).
    # Lit a 65 C (teste le 2026-10-06) : a 100 C la piece sortait bombee au centre
    # (le bas reste trop chaud et se retracte plus que le haut en refroidissant).
    'hot_plate_temp': '65',
    'hot_plate_temp_initial_layer': '65',
    'during_print_exhaust_fan_speed': '0',
    'activate_air_filtration': '0',
    # Prechauffe de la chambre avant la 1re couche (lit deja chaud apres START_PRINT).
    'filament_start_gcode': (
        ';filament start gcode\n'
        # Le G-code machine finit a Z1 (> hauteur de 1re couche) : seuil a 1re couche + 1 mm pour que
        # la prechauffe ait bien lieu au demarrage, mais pas en cours d'impression.
        '{if (position[2] > first_layer_height + 1) }\n'
        'M104 S[nozzle_temperature]\n'
        '{else}\n'
        '; --- Prechauffe chambre PA12-CF : capot ferme, le lit chauffe l\'enceinte ---\n'
        'G1 Z10 F600 ; leve la buse au-dessus du plateau\n'
        'M104 S170 ; buse en attente : evite le suintement et la degradation du PA\n'
        'M117 Prechauffe chambre 5 min\n'
        'G4 S300 ; duree de prechauffe en secondes (300 = 5 min)\n'
        'M109 S[first_layer_temperature] ; remonte la buse a la temperature 1re couche et attend\n'
        'G1 Z1 F600 ; revient a la hauteur de fin du G-code de demarrage\n'
        '{endif}\n'
    ),
}

OBJECT = {
    'layer_height': '0.2',
    'wall_loops': '6',
    'top_shell_layers': '5',
    'bottom_shell_layers': '5',
    'sparse_infill_density': '40%',
    'sparse_infill_pattern': 'triangles',
    'outer_wall_speed': '70',
    'inner_wall_speed': '80',
    'sparse_infill_speed': '100',
    'internal_solid_infill_speed': '80',
    'top_surface_speed': '60',
    'gap_infill_speed': '60',
    # Pas de lissage : la couche tres longue refroidit la jonction bras/colonne (adherence entre couches).
    'ironing_type': 'no ironing',
    # Premiere couche lente : meilleur ecrasement sur le plateau (anti-warping).
    'initial_layer_speed': '30',
    'initial_layer_infill_speed': '40',
}
OBJECT_IDS = ('4', '5')  # SupportAxeX.STEP

# Supports d'axe X imprimes a plat (Z de la CAO vers le haut) : l'effort principal (Y de la CAO)
# est alors dans le plan des couches. Maillage centre sur l'origine, demi-hauteur 12.75 mm.
# Plateau 5 centre en (374, -154) ; pieces espacees de 110 mm en Y (bordure de 15 mm comprise).
FLAT = {'4': '1 0 0 0 1 0 0 0 1 374 -99 12.75', '5': '1 0 0 0 1 0 0 0 1 374 -209 12.75'}


def patch_items(text):
    for oid, tr in FLAT.items():
        text, n = re.subn(r'(<item objectid="%s" [^>]*transform=")[^"]*(")' % oid, r'\g<1>%s\g<2>' % tr, text)
        assert n == 1, oid
    return text


def patch_project(text):
    cfg = json.loads(text)
    for k, v in FILAMENT.items():
        cfg[k][PA] = v
    diff = cfg['different_settings_to_system']
    keys = set(filter(None, diff[2].split(';'))) | set(FILAMENT)
    diff[2] = ';'.join(sorted(keys))
    return json.dumps(cfg, indent=4, ensure_ascii=False) + '\n'


def patch_filament(text):
    cfg = json.loads(text)
    for k, v in FILAMENT.items():
        cfg[k] = [v]
    return json.dumps(cfg, indent=4, ensure_ascii=False) + '\n'


def patch_model(text):
    for oid in OBJECT_IDS:
        m = re.search(r'(  <object id="%s">\n)(.*?)(    <part )' % oid, text, re.S)
        head = m.group(2)
        for k in OBJECT:
            head = re.sub(r'    <metadata key="%s" value="[^"]*"/>\n' % k, '', head)
        head += ''.join('    <metadata key="%s" value="%s"/>\n' % kv for kv in OBJECT.items())
        text = text[:m.start(2)] + head + text[m.end(2):]
    return text


with zipfile.ZipFile(SRC) as zi, zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as zo:
    for item in zi.infolist():
        data = zi.read(item.filename)
        if item.filename == 'Metadata/project_settings.config':
            data = patch_project(data.decode('utf-8')).encode('utf-8')
        elif item.filename == 'Metadata/filament_settings_1.config':
            data = patch_filament(data.decode('utf-8')).encode('utf-8')
        elif item.filename == 'Metadata/model_settings.config':
            data = patch_model(data.decode('utf-8')).encode('utf-8')
        zo.writestr(item, data)
print('OK ->', DST)
