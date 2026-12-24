"""Saved OSM snapshot -> source-aware survey package. No imagery digitisation."""
from pathlib import Path
from xml.etree import ElementTree as ET
from datetime import datetime, timezone
from collections import Counter
import csv
import hashlib
import html
import json
import math

from pyproj import CRS, Transformer
from shapely import transform as map_transform
from shapely.geometry import Point, LineString, Polygon, mapping, shape
from shapely.ops import unary_union, substring

ROOT = Path(__file__).resolve().parents[1]
LAT, LON, R = 39.895371, 32.705662, 50.0
LOCAL_PROJ = f'+proj=aeqd +lat_0={LAT} +lon_0={LON} +datum=WGS84 +units=m +no_defs'
CRS_LOCAL = CRS.from_proj4(LOCAL_PROJ)
TO_LOCAL = Transformer.from_crs(4326, CRS_LOCAL, always_xy=True)
TO_GEO = Transformer.from_crs(CRS_LOCAL, 4326, always_xy=True)
CIRCLE = Point(0, 0).buffer(R, quad_segs=180)
NOW = datetime.now(timezone.utc).isoformat()
PHOTO_CATALOG = json.loads((ROOT/'krokiler/fotograf_tabanli_modeller.json').read_text()) if (ROOT/'krokiler/fotograf_tabanli_modeller.json').exists() else None
OSM_URL = 'https://api.openstreetmap.org/api/0.6/map?bbox=32.7040,39.8941,32.7073,39.8967'
OSM_LICENSE = 'ODbL-1.0'
FEATURES, ROADS, BUILDINGS, DESIGNS, GREEN_AREAS = [], [], [], [], []


def write_json(path, obj):
    (ROOT / path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def xy3(p, y=0):
    return [round(p[0], 6), y, round(-p[1], 6)]


def source_osm(e):
    return {'id': f'osm:{e.tag}/{e.get("id")}',
            'url': f'https://www.openstreetmap.org/{e.tag}/{e.get("id")}',
            'version': int(e.get('version')), 'timestamp': e.get('timestamp'),
            'license': OSM_LICENSE, 'snapshot': 'kaynaklar/osm_map.osm'}


def add_feature(fid, layer, geom, sources, **props):
    # RFC 7946: lon, lat. No projected coordinates in GeoJSON geometry.
    feature = {'type': 'Feature', 'id': fid,
               'geometry': mapping(map_transform(geom, TO_GEO.transform, interleaved=False)) if geom is not None else None,
               'properties': {'layer': layer, 'sources': sources, **props}}
    FEATURES.append(feature)
    return feature


def parts(g, kind):
    if g.geom_type == kind:
        return [g]
    if hasattr(g, 'geoms'):
        return [p for x in g.geoms for p in parts(x, kind)]
    return []


def polygon_data(g):
    return [{'outer': [[round(x, 6), round(y, 6)] for x, y in p.exterior.coords],
             'holes': [[[round(x, 6), round(y, 6)] for x, y in ring.coords] for ring in p.interiors]}
            for p in parts(g, 'Polygon')]


def tags(e):
    return {x.get('k'): x.get('v') for x in e.findall('tag')}


root = ET.parse(ROOT / 'kaynaklar/osm_map.osm').getroot()
nodes = {n.get('id'): TO_LOCAL.transform(float(n.get('lon')), float(n.get('lat')))
         for n in root.findall('node')}
add_feature('bolge-siniri', 'bolge_siniri', CIRCLE,
            [{'id': 'kullanici-merkezi', 'url': 'https://maps.app.goo.gl/dqBj2RHGrtqkr86T7',
              'license': 'user-provided coordinate; no Google geometry reused'}],
            name='50 m yarıçap / 100 m çap', radius_m=R,
            verification_status='kullanici_merkezinden_jeodezik_hesap',
            circle_segments=720, maximum_chord_error_m=0.000476,
            center=[LON, LAT], geometry_role='survey_boundary')

for w in root.findall('way'):
    ts = tags(w)
    if not (ts.get('highway') or ts.get('building')):
        continue
    refs = [v.get('ref') for v in w.findall('nd')]
    if any(ref not in nodes for ref in refs):
        raise ValueError(f'Incomplete OSM way {w.get("id")}')
    coords = [nodes[ref] for ref in refs]
    original = LineString(coords) if ts.get('highway') else Polygon(coords)
    if not original.is_valid:
        raise ValueError(f'Invalid original geometry {w.get("id")}')
    clipped = original.intersection(CIRCLE)
    if clipped.is_empty:
        continue
    src = source_osm(w)
    is_clipped = not CIRCLE.covers(original)
    fid = f'osm-way-{w.get("id")}'
    if ts.get('highway'):
        layer = 'yol_ekseni'
        add_feature(fid, layer, clipped, [src], name=ts.get('name', 'İsimsiz konut yolu'),
                    osm_tags=ts, clipped_to_circle=is_clipped, length_m=round(clipped.length, 3),
                    verification_status='acik_harita_kaydi_sahada_dogrulanmadi',
                    measured_width_m=None, pavement_width_m=None, curb_height_m=None,
                    elevation_m=None, geometry_role='centerline_not_road_edges')
        item = {'id': fid, 'name': ts.get('name', 'İsimsiz konut yolu'), 'source': src,
                'geometry_xy': mapping(clipped), 'length_m': round(clipped.length, 3),
                'measured_width_m': None, 'elevation_m': None, 'osm_tags': ts,
                'clipped_to_circle': is_clipped}
        ROADS.append(item)
    else:
        layer = 'bina_izi'
        label = f'B{len(BUILDINGS)+1:02d}'
        add_feature(fid, layer, clipped, [src], name=label, osm_tags=ts,
                    clipped_to_circle=is_clipped,
                    verification_status='acik_harita_izi_sahada_dogrulanmadi',
                    measured_height_m=None, entrance_location=None,
                    original_footprint_area_m2=round(original.area, 3),
                    footprint_area_note='OSM poligonu alanı; kafe kullanım alanı veya iç mekân ölçüsü değildir')
        item = {'id': fid, 'label': label, 'source': src, 'geometry_xy': mapping(clipped),
                'polygons_xy': polygon_data(clipped), 'original_geometry_xy': mapping(original),
                'measured_height_m': None, 'preview_height_m': 6.0,
                'height_source': 'D03: yalnız kütle gösterimi için tasarım yüksekliği; gerçek kat sayısı değildir',
                'clipped_to_circle': is_clipped}
        BUILDINGS.append(item)

for w in root.findall('way'):
    ts=tags(w)
    if ts.get('landuse') not in {'grass','meadow','village_green'} and ts.get('leisure') not in {'garden','park'} and ts.get('natural') not in {'scrub','wood'}:
        continue
    refs=[x.get('ref') for x in w.findall('nd')]
    if len(refs)<4 or refs[0]!=refs[-1] or any(ref not in nodes for ref in refs):
        continue
    geom=Polygon([nodes[ref] for ref in refs]).intersection(CIRCLE)
    if geom.is_empty:
        continue
    src=source_osm(w);fid=f'osm-way-{w.get("id")}'
    add_feature(fid,'yesil_alan',geom,[src],name='OSM çim/yeşil alan kaydı',osm_tags=ts,
                verification_status='acik_harita_kaydi_sahada_dogrulanmadi',
                clipped_to_circle=True,mapped_area_m2=round(geom.area,3),
                species='tür belirsiz',measured_dimensions_m=None,
                note='Alan OSM poligonundan hesaplandı; saha ölçüsü ve tekil ağaç kaydı değildir')
    GREEN_AREAS.append({'id':fid,'source':src,'osm_tags':ts,'geometry_xy':mapping(geom),
                        'polygons_xy':polygon_data(geom),'mapped_area_m2':round(geom.area,3),
                        'verification_status':'OSM_not_field_verified','species':'tür belirsiz'})

# No inferred street furniture, trees, crossings or door points.
mapped_objects = []
for n in root.findall('node'):
    ts = tags(n)
    pt = Point(nodes[n.get('id')])
    if not CIRCLE.covers(pt):
        continue
    if ts.get('natural') == 'tree':
        layer = 'agac'
    elif ts.get('entrance'):
        layer = 'bina_girisi'
    elif ts.get('highway') == 'crossing':
        layer = 'yaya_gecidi'
    elif ts.get('amenity') in {'bench', 'waste_basket', 'bicycle_parking', 'shelter'} or ts.get('highway') in {'street_lamp', 'bus_stop'} or ts.get('barrier'):
        layer = 'sokak_objesi'
    else:
        continue
    add_feature(f'osm-node-{n.get("id")}', layer, pt, [source_osm(n)], osm_tags=ts,
                verification_status='acik_harita_kaydi_sahada_dogrulanmadi',
                measured_dimensions_m=None, species=ts.get('species', 'tür belirsiz') if layer == 'agac' else None)
    mapped_objects.append({'id': f'osm-node-{n.get("id")}', 'type': layer, 'position': xy3(pt.coords[0]),
                           'source': source_osm(n), 'dimensions_m': None, 'osm_tags': ts})

# All widths below are explicit game blockout parameters, never survey measurements.
road_full = unary_union([shape(r['geometry_xy']) for r in ROADS])
road_surface = road_full.buffer(3.0, cap_style=2, join_style=2).intersection(CIRCLE)
building_union = unary_union([shape(b['geometry_xy']) for b in BUILDINGS])
sidewalk = road_full.buffer(4.5, cap_style=2, join_style=2).difference(road_surface).difference(building_union).intersection(CIRCLE)
for fid, layer, geom, note in [
    ('design-road', 'tasarim_yol_yuzeyi', road_surface, 'D01: 6 m yol genişliği yalnız önizleme; ölçülmedi'),
    ('design-sidewalk', 'tasarim_kaldirim', sidewalk, 'D02: her yanda en çok 1,5 m öneri bandı; mevcut kaldırım değildir'),
]:
    add_feature(fid, layer, geom, [r['source'] for r in ROADS],
                verification_status='tasarim_varsayimi', design_note=note,
                geometry_role='game_blockout_only', measured_dimensions_m=None)
    DESIGNS.append({'id': fid, 'layer': layer, 'polygons_xy': polygon_data(geom),
                    'geometry_xy': mapping(geom), 'note': note, 'source_ids': [r['source']['id'] for r in ROADS]})

cafe_nodes = [n for n in root.findall('node') if tags(n).get('amenity') == 'cafe']
inside = []
for n in cafe_nodes:
    pt = Point(nodes[n.get('id')])
    if not CIRCLE.covers(pt):
        continue
    ts = tags(n)
    fid = f'osm-node-{n.get("id")}'
    containing = [b['id'] for b in BUILDINGS if shape(b['original_geometry_xy']).covers(pt)]
    add_feature(fid, 'kafe_isletme_noktasi', pt, [source_osm(n)], name=ts['name'],
                verification_status='OSM_isletme_noktasi_kapi_degil',
                    distance_to_center_m=round(math.hypot(pt.x, pt.y), 3), osm_tags=ts,
                entrance_verified=False, containing_building_candidates=containing)
    inside.append({'id': fid, 'name': ts['name'], 'position': xy3(pt.coords[0]),
                   'location_xy': list(pt.coords[0]), 'source': source_osm(n),
                   'distance_to_center_m': round(math.hypot(pt.x, pt.y), 3),
                   'entrance_verified': False, 'building_candidates': containing,
                   'membership_status': 'OSM işletme noktası içeride; müşteri kapısı bilinmiyor'})
    add_feature(fid + '-entrance-unlocated', 'kafe_girisi', None, [source_osm(n)],
                name=ts['name'] + ' — giriş konumu bilinmiyor', cafe_id=fid,
                verification_status='eksik_saha_olcusu', entrance_position=None,
                missing_task='Kapı eşiği orta noktasını iki sabit bina köşesine göre ölç; iç ve dış aynı door_anchor kaydını kullansın')

pilot = inside[0]
pilot_point = Point(pilot['location_xy'])
pilot_road = next(r for r in ROADS if r['name'] == '1950. Sokak')
centerline = shape(pilot_road['geometry_xy'])
inspection_station = centerline.interpolate(centerline.project(pilot_point))

# Optional technical walk along a proposed sidewalk; ends at a public-side survey station.
# It is deliberately never extended to the cafe POI or an invented door.
offsets = parts(centerline.offset_curve(-3.75), 'LineString') + parts(centerline.offset_curve(3.75), 'LineString')
offsets.sort(key=lambda p: p.distance(pilot_point))
walk = None
for offset in offsets:
    trimmed = offset.intersection(CIRCLE.buffer(-0.5))
    for piece in parts(trimmed, 'LineString'):
        # Begin from the northern end, then stop across from the cafe POI.
        if piece.coords[0][1] < piece.coords[-1][1]:
            piece = LineString(list(piece.coords)[::-1])
        end = piece.project(pilot_point)
        if end <= 2:
            continue
        candidate = substring(piece, 0.5, end)
        if candidate.buffer(0.3).difference(sidewalk).area < 1e-6 and not candidate.buffer(0.3).intersects(building_union):
            walk = candidate
            break
    if walk is not None:
        break

route = {'status': 'blocked_missing_real_door_and_interior',
         'real_world_verified': False, 'continuous_street_to_interior_verified': False,
         'door_anchor': None, 'exterior_door_anchor_id': None, 'interior_door_anchor_id': None,
         'door_anchor_validation': {'status': 'not_run', 'reason': 'Gerçek kapı ve iç ölçü kaynağı yok; null==null başarı sayılmaz'},
         'inspection_station': {'position': xy3(inspection_station.coords[0]),
                                'source': pilot_road['source'],
                                'status': 'OSM yol ekseninde hesaplanan saha bakış noktası; yaya güvenliği doğrulanmadı'},
         'segments': [
             {'from': 'sokak', 'to': 'kaldirim', 'status': 'unverified_width_curb_and_ramp'},
             {'from': 'kaldirim', 'to': 'gercek_kapi', 'status': 'blocked_unlocated_door'},
             {'from': 'gercek_kapi', 'to': 'ic_mekan', 'status': 'blocked_no_measured_plan'}],
         'technical_preview': {'status': 'available_design_only' if walk is not None else 'unavailable',
                               'not_a_real_entrance_route': True,
                               'note': 'D02 öneri bandında teknik yürüme; kafe kapısına ulaşma iddiası yok',
                               'capsule_radius_m': 0.3, 'eye_height_m': 1.65,
                               'position_y_m': 1.8,
                               'waypoints': [xy3(p, 1.8) for p in walk.coords] if walk is not None else [],
                               'length_m': round(walk.length, 3) if walk is not None else None}}

caps = []
for road in ROADS:
    for line in parts(shape(road['geometry_xy']), 'LineString'):
        for coord in [line.coords[0], line.coords[-1]]:
            if abs(math.hypot(*coord) - R) < 0.01:
                caps.append({'id': f'end-{len(caps)+1}', 'road_id': road['id'],
                             'position': xy3(coord), 'status': 'design_decision',
                             'decision': 'D04', 'treatment': 'Daire dışında duman/sis ile görüşü yumuşat; görünmez yürüme sınırı. Gerçek duvar veya ağaç ekleme.'})

scene = {'schema_version': '1.0.0', 'generated_at': NOW,
         'stage': 'source_based_outdoor_blockout_pilot_fieldwork_pending',
         'coordinate_system': {'units': 'metres', 'origin_wgs84': [LON, LAT],
                               'projection': LOCAL_PROJ,
                               'axes': {'x': 'east', 'y': 'up', 'z': 'south'},
                               'from_local_xy': '[east, north] -> [east, height, -north]',
                               'vertical_datum': None, 'ground_y': 0,
                               'ground_y_status': 'D05: düz önizleme zemini; ölçülmüş kot değil'},
         'boundary': {'radius_m': R, 'polygon_xy': polygon_data(CIRCLE)[0]['outer']},
         'sources': {'osm_snapshot': 'kaynaklar/osm_map.osm',
                     'attribution': '© OpenStreetMap contributors', 'license': OSM_LICENSE,
                     'url': 'https://www.openstreetmap.org/copyright'},
         'roads': ROADS, 'buildings': BUILDINGS,
         'sidewalks': {'verified': [], 'design_preview': [d for d in DESIGNS if d['id']=='design-sidewalk'],
                       'status': 'field_survey_needed'},
         'design_surfaces': DESIGNS,
         'green_areas': GREEN_AREAS,
         'trees': [o for o in mapped_objects if o['type']=='agac'],
         'street_objects': [o for o in mapped_objects if o['type']=='sokak_objesi'],
         'crossings': [o for o in mapped_objects if o['type']=='yaya_gecidi'],
         'cafes': inside,
         'pilot_cafe': {'id': pilot['id'], 'name': pilot['name'], 'selection': 'Resmî site ve OSM konumu mevcut',
                        'possible_building_ids': pilot['building_candidates'],
                        'building_assignment': 'Nokta poligonun içinde; tüm binanın kafe olduğu doğrulanmadı',
                        'facade': {'status': 'not_modelled_requires_permission_and_measurements', 'geometry': None},
                        'entrance': {'status': 'unlocated', 'door_anchor_id': None, 'world_position': None,
                                     'width_m': None, 'height_m': None, 'threshold_height_m': None},
                        'interior': {'status': 'blocked_no_measured_or_permitted_reference',
                                     'floor_area_m2': None, 'geometry': None, 'objects': [],
                                     'world_transform': None, 'door_anchor_id': None}},
         'route': route, 'boundary_treatments': caps,
         'design_decisions': [
             {'id': 'D01', 'parameter': 'road_preview_width_m', 'value': 6, 'status': 'design_not_measured'},
             {'id': 'D02', 'parameter': 'sidewalk_preview_width_m', 'value': 1.5, 'preview_height_m': 0.15,
              'status': 'design_not_measured', 'note': 'Kot ve genişlik yalnız önizleme; bina izleri bandı keser'},
             {'id': 'D03', 'parameter': 'building_preview_height_m', 'value': 6, 'status': 'design_not_measured'},
             {'id': 'D04', 'parameter': 'boundary_treatment', 'value': 'fog_and_circular_walk_limit', 'status': 'design'},
             {'id': 'D05', 'parameter': 'ground_plane_y_m', 'value': 0, 'status': 'design_not_measured'}],
         'unverified_layers': ['sidewalk', 'curb', 'stairs', 'ramps', 'elevations', 'trees', 'planters',
                               'benches', 'lights', 'bins', 'signs', 'barriers', 'bus_stops', 'bicycle_parking', 'cafe_doors'],
         'release_gates': ['Gerçek giriş ölçülmeli', 'Kaldırımın net geçiş genişliği ve kotu ölçülmeli',
                           'İzinli iç mekân referansları ve en az bir yatay ölçek ölçüsü alınmalı',
                           'Tek door_anchor ile dış/iç transformları doğrulanmalı',
                           'Kapsül çarpışması ile sokak-kaldırım-kapı-iç mekân kesintisiz rota sınanmalı']}
if PHOTO_CATALOG:
    scene['stage']='source_based_outdoor_with_uncalibrated_photo_appearance_assets'
    scene['photo_appearance_models']={
        'catalog_file':'krokiler/fotograf_tabanli_modeller.json',
        'viewer':'web/model-inceleme.html','visual_study_pilot':'deluna',
        'metric_calibrated':False,'map_geometry_unmodified':True,
        'models':[{'id':c['id'],'asset_file':c['asset_file'],'source_id':c['source']['id'],
                   'world_transform':None,'measured_area_m2':None} for c in PHOTO_CATALOG['cafes']]}
    scene['pilot_cafe']['interior']['appearance_assets']=[
        c['asset_file'] for c in PHOTO_CATALOG['cafes'] if c['id']=='bam']
    scene['pilot_cafe']['interior']['appearance_note']='BAM fotoğrafından masa üstü ve dekor varlıkları var; bunlar tam iç plan veya gerçek kapı yerleşimi değildir.'
write_json('pilot_sahne.json', scene)
layer_counts = Counter(f['properties']['layer'] for f in FEATURES)
for missing_layer in ['kaldirim','yaya_gecidi','kavsak','agac','agac_sirasi','cali','saksi','yesil_alan','sokak_objesi','bina_girisi']:
    layer_counts.setdefault(missing_layer,0)
write_json('bolge.geojson', {'type': 'FeatureCollection', 'name': 'Mutlukent 1950 Sokak — 100 m',
                           'metadata': {'generated_at': NOW, 'center_wgs84': [LON, LAT],
                                        'radius_m': R, 'geometry_crs': 'OGC:CRS84',
                                        'license': OSM_LICENSE, 'attribution': '© OpenStreetMap contributors',
                                        'layer_counts': dict(layer_counts),
                                        'missing_layers_are_not_absent_in_real_life': True,
                                        'empty_layer_status': 'not_recorded_in_snapshot_field_survey_pending',
                                        'design_layers': ['tasarim_yol_yuzeyi', 'tasarim_kaldirim'],
                                        'unlocated_entrances_have_null_geometry': True}, 'features': FEATURES})

# Fully offline, north-up metric SVG. Only metric map data enters this document.
S, CX, CY = 6.6, 430, 456
def svg_path(g):
    out = []
    for p in parts(g, 'Polygon'):
        for ring in [p.exterior, *p.interiors]:
            out.append('M'+' L'.join(f'{CX+x*S:.3f},{CY-y*S:.3f}' for x,y in ring.coords)+' Z')
    for line in parts(g, 'LineString'):
        out.append('M'+' L'.join(f'{CX+x*S:.3f},{CY-y*S:.3f}' for x,y in line.coords))
    return ' '.join(out)

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1000" viewBox="0 0 1400 1000">',
       '<title>Mutlukent 1950. Sokak, 50 m yarıçaplı kaynak ve eksik veri planı</title>',
       '<desc>OSM yol eksenleri ve bina izleri. Sarı taralı kaldırım bandı tasarımdır. Gerçek girişler ve sokak objeleri bilinmiyor.</desc>',
       '<defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="#d7a44b" stroke-width="1"/></pattern></defs>',
       '<rect width="1400" height="1000" fill="#f2f0e9"/>',
       '<g font-family="Arial,sans-serif" fill="#203c3a">',
       '<text x="56" y="52" font-size="15" letter-spacing="3">SAHA ATLASI / 01</text>',
       '<text x="56" y="90" font-size="29" font-weight="bold">Mutlukent · 1950. Sokak</text>',
       '<text x="56" y="117" font-size="15">39.895371, 32.705662 · 50 m yarıçap · İlk kaynak teslimi</text>',
       f'<path d="{svg_path(CIRCLE)}" fill="#e6e5dc"/>']
for green in GREEN_AREAS:
    svg.append(f'<path d="{svg_path(shape(green["geometry_xy"]))}" fill="#bbcc9e" stroke="#8aa575" stroke-width="1"/>')
svg += [f'<path d="{svg_path(road_surface)}" fill="#c6ceca"/>',
        f'<path d="{svg_path(sidewalk)}" fill="url(#hatch)" stroke="#c89230" stroke-width="1" stroke-dasharray="4 4"/>']
for b in BUILDINGS:
    g=shape(b['geometry_xy']); q=g.representative_point()
    pilot_building=b['id'] in pilot['building_candidates']
    svg.append(f'<path d="{svg_path(g)}" fill="{"#9ebdaf" if pilot_building else "#d6d2c6"}" stroke="#657970" stroke-width="1.2"/>')
    if g.area>15:
        svg.append(f'<text x="{CX+q.x*S:.1f}" y="{CY-q.y*S:.1f}" text-anchor="middle" font-size="12">{b["label"]}</text>')
for road in ROADS:
    g=shape(road['geometry_xy'])
    svg.append(f'<path d="{svg_path(g)}" fill="none" stroke="#3b615d" stroke-width="2" stroke-dasharray="7 5"/>')
    mid=g.interpolate(g.length*.55)
    svg.append(f'<text x="{CX+mid.x*S+12:.1f}" y="{CY-mid.y*S:.1f}" font-size="11" fill="#3b615d" stroke="#f2f0e9" stroke-width="3" paint-order="stroke">{html.escape(road["name"])}</text>')
if walk is not None:
    svg.append(f'<path d="{svg_path(walk)}" fill="none" stroke="#cf681c" stroke-width="4" stroke-dasharray="5 5"/>')
for cafe in inside:
    x,y=cafe['location_xy']; xp,yp=CX+x*S,CY-y*S
    svg += [f'<circle cx="{xp}" cy="{yp}" r="7" fill="#1c635a" stroke="white" stroke-width="2"/>',
            f'<path d="M{xp-8} {yp-12} L{xp-54} {yp-47}" fill="none" stroke="#1c635a"/>',
            f'<rect x="{xp-175}" y="{yp-82}" width="192" height="34" rx="6" fill="#fffdf6"/>',
            f'<text x="{xp-167}" y="{yp-61}" font-size="13">BAM · işletme noktası</text>']
svg += [f'<path d="{svg_path(CIRCLE)}" fill="none" stroke="#1c635a" stroke-width="2" stroke-dasharray="9 5"/>',
        f'<path d="M{CX-6} {CY}h12 M{CX} {CY-6}v12" stroke="#54716b"/>',
        '<path d="M772 188v-48l-7 16m7-16l7 16" fill="none" stroke="#203c3a" stroke-width="2"/>',
        '<text x="766" y="128" font-size="16">K</text>',
        '<text x="56" y="842" font-size="15">Ölçek çubuğu · metre</text>',
        f'<path d="M56 863h{20*S}" stroke="#203c3a" stroke-width="5"/>',
        f'<path d="M56 857v12 M{56+10*S} 857v12 M{56+20*S} 857v12" stroke="#203c3a" stroke-width="2"/>',
        f'<text x="53" y="891" font-size="13">0</text><text x="{51+10*S}" y="891" font-size="13">10</text><text x="{49+20*S}" y="891" font-size="13">20 m</text>',
        '<text x="56" y="932" font-size="13">© OpenStreetMap contributors · ODbL 1.0 · Kaynak: kaynaklar/osm_map.osm</text>',
        '<text x="56" y="954" font-size="13">Baskıda yeniden boyutlandırılırsa sayısal ölçek yerine ölçek çubuğunu kullanın.</text>']
legend = [
    ('100 METRELİK DAİRE', 23, True),
    (f'{len(ROADS)} yol ekseni · {len(BUILDINGS)} bina izi', 19, True),
    ('BAM: OSM noktası içeride; gerçek kapı bilinmiyor.', 14, False),
    ('Bina izleri sahada doğrulanmadı.', 14, False),
    ('',14,False),
    ('GÖSTERİM',17,True),
    ('Yeşil kesikli çizgi: OSM yol ekseni',14,False),
    ('Gri poligon: OSM bina izi',14,False),
    ('Açık yeşil alan: OSM çim kaydı',14,False),
    ('Yeşil nokta: kafe işletme noktası, kapı değil',14,False),
    ('Sarı tarama: önerilen kaldırım / D02',14,False),
    ('Gri yol yüzeyi: 6 m önizleme genişliği / D01',14,False),
    ('Turuncu çizgi: yalnız teknik yürüme önizlemesi',14,False),
    ('',14,False),
    ('SAHA VERİSİ BEKLENİYOR',17,True),
    ('Gerçek kaldırım kenarları ve net geçiş genişliği',14,False),
    ('Bordür, basamak, rampa ve kotlar',14,False),
    ('Müşteri kapıları, bahçe girişleri, geçitler',14,False),
    ('Ağaç, saksı, lamba, bank, tabela ve teras',14,False),
    ('Haritada sıfır kayıt, sahada yok demek değildir.',14,True),
    ('',14,False),
    ('SINIR VE PİLOT',17,True),
    ('Daire dışında sis: oyun tasarım kararı / D04',14,False),
    ('BAM noktası B08 bina izinin içinde.',14,False),
    ('Tüm binanın kafe olduğu doğrulanmadı.',14,False),
    ('Kapı ve ölçekli iç plan gelmeden rota tamamlanamaz.',14,True),
    ('İç mekân alanı veya yerleşimi uydurulmadı.',14,False)]
y=181
for text,size,bold in legend:
    svg.append(f'<text x="850" y="{y}" font-size="{size}" font-weight="{"bold" if bold else "normal"}">{html.escape(text)}</text>')
    y+=29 if size<20 else 40
svg+=['</g></svg>']
(ROOT/'bolge_plani.svg').write_text('\n'.join(svg))

osm_hash=hashlib.sha256((ROOT/'kaynaklar/osm_map.osm').read_bytes()).hexdigest()
write_json('kaynaklar/kaynak_kaydi.json', {
    'generated_at': NOW, 'snapshot_sha256': osm_hash,
    'sources': [
        {'id': 'user-center', 'url': 'https://maps.app.goo.gl/dqBj2RHGrtqkr86T7',
         'resolved_url': 'https://www.google.com/maps/search/39.895371,+32.705662',
         'use': 'Yalnız kullanıcının belirlediği merkez koordinatı'},
        {'id': 'osm-current-map', 'url': OSM_URL, 'local_file': 'kaynaklar/osm_map.osm',
         'license': OSM_LICENSE, 'retrieved_on': '2026-12-24', 'sha256': osm_hash,
         'use': 'Yol eksenleri, bina izleri, kafe işletme noktaları'},
        {'id': 'osm-license', 'url': 'https://www.openstreetmap.org/copyright', 'use': 'Atıf ve lisans'},
        {'id': 'bam-official', 'url': 'https://www.bamboardgame.com/',
         'use': 'İşletme kimliği ve No:9 adresi; geometri veya kaplama kaynağı değil'},
        {'id': 'google-maps-urls', 'url': 'https://developers.google.com/maps/documentation/urls/get-started',
         'use': 'Harici keşif ve panorama arama bağlantıları; kapsam doğrulaması değil'},
        {'id': 'google-photos-api', 'url': 'https://developers.google.com/maps/documentation/places/web-service/place-photos',
         'use': 'Resmî API/attribution koşulları; API oturumu sağlanmadı, fotoğraf alınmadı'}],
    'google_media': {'downloaded': bool(PHOTO_CATALOG), 'mapped_street_or_building_geometry_traced': False,
                     'used_as_model_appearance_reference': bool(PHOTO_CATALOG),
                     'source_photo_pixels_embedded_in_model_textures':False,
                     'official_places_api_available': False,
                     'photos_in_viewer': 'four_attributed_local_reference_photos' if PHOTO_CATALOG else 'links_only'},
    'individual_google_photo_sources':[c['source'] for c in PHOTO_CATALOG['cafes']] if PHOTO_CATALOG else [],
    'notes': ['Eski Overpass kopyaları güncel geometriye karıştırılmadı.',
              'Snapshot nesne zaman damgaları ölçüm tarihi değildir.',
              'Kaynaklı açık harita verisi, saha doğrulaması anlamına gelmez.']})

with (ROOT/'saha_gorevleri.csv').open('w', encoding='utf-8-sig', newline='') as f:
    out=csv.writer(f)
    out.writerow(['id','oncelik','hedef','gorev','kabul_kosulu','durum'])
    tasks=[
        ('F01','P0','BAM kapısı','Müşteri kapısının eşiğini iki bina köşesine bağlayan mesafeleri ve kapı yönünü ölç; dışarıdan içeri tek video çek','Kaynaklı ortak door_anchor; kapı genişliği/yüksekliği ve eşik kotu','bekliyor'),
        ('F02','P0','1950. Sokak kaldırımı','Sokak-kaldırım-kapı hattında her 2 m ve her daralmada net geçiş genişliğini ölç','Ağaç/saksı/direk/masa dahil en dar geçiş belirli; bordür/rampa kotları mevcut','bekliyor'),
        ('F03','P0','BAM iç plan','İzin al; en az bir yatay referans uzunluğu, duvarların uzunluğu ve yönleri, kapı açıklıkları ve sabit tezgâhı ölç','Ölçekli krokiyi kapı eşiğine bağlayan ölçü zinciri','bekliyor'),
        ('F04','P1','Dairedeki işletmeler','No:4/8/9/12 müşteri girişlerini ve güncel tabelaları kontrol et; girişlerin daireye göre yerini ölç','Eski adlar ayrılmış ve daire üyeliği kapı noktasına göre çözülmüş','bekliyor'),
        ('F05','P1','Ağaç ve bitkiler','Daireyi dolaşıp her ağaç, çalı ve saksıyı sabit köşelere bağla; tür bilinmiyorsa belirsiz yaz','Konum, gövde/taç çapı; tahmini boylar açıkça işaretli','bekliyor'),
        ('F06','P1','Sokak objeleri','Bank, lamba, kutu, tabela, bariyer, durak ve bisiklet parkını numaralı fotoğraflarla kaydet','Her obje tür, konum, boyut kaynağı ve kaldırım engeli ile kayıtlı','bekliyor'),
        ('F07','P1','BAM mobilya','Sandalyenin ön, yan ve arka görünüşünü çek; oturum yüksekliği ve masa genişliğini ölç','İzinli fotoğraflar ve ölçülü obje listesi','bekliyor'),
        ('F08','P1','BAM aydınlatma','Lamba çapını ve zeminden yüksekliğini ölç; gündüz/gece genel görünüş çek','Yerleşim ve boyutlar; kişisel veri içermeyen izinli referans','bekliyor'),
        ('F09','P1','BAM cephe/teras','Cephenin dik görünüşünü, saçak ve tabela ölçülerini, bahçe sınırı ve geçişleri kaydet','Cephe, teras ve bina kullanım sınırı ayrı ölçülmüş','bekliyor'),
        ('F10','P1','Yol bağlantıları','1950. Sokak OSM iç uç noktasının gerçek devamını, isimsiz yolun adını ve kavşak/geçit durumunu kontrol et','Kesişim, çıkmaz veya özel geçiş durumu saha kaynağıyla belli','bekliyor')]
    out.writerows(tasks)

write_json('web/veri.json', {'scene': scene, 'candidates': json.loads((ROOT/'kaynaklar/kafe_adaylari.json').read_text()) if (ROOT/'kaynaklar/kafe_adaylari.json').exists() else []})
if (ROOT/'kaynaklar/kafe_adaylari.json').exists():
    candidates=json.loads((ROOT/'kaynaklar/kafe_adaylari.json').read_text())
    fields=['id','kafe','adres','poi_enlem','poi_boylam','poi_uzaklik_m','koordinat_lisansi','koordinat_durumu',
            'giris_enlem','giris_boylam','giris_durumu','daire_uyeligi','google_maps','google_fotograflar',
            'fotograf_baglanti_durumu','street_view','street_view_durumu','resmi_kaynak',
            'giris_ref','cephe_ref','teras_ref','tezgah_ref','oturma_ref','mobilya_ref','aydinlatma_ref','dekor_ref',
            'eksik_cekimler','kaynaklar','notlar','olasi_es_ad']
    with (ROOT/'kafe_envanteri.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f);out.writerow(fields)
        for c in candidates:
            ref=c['reference_status']
            distance=None
            if c.get('lat') is not None:
                x,y=TO_LOCAL.transform(c['lon'],c['lat']);distance=round(math.hypot(x,y),3)
            out.writerow([c['id'],c['name'],c['address'],c.get('lat'),c.get('lon'),distance,
                          c['coordinate_license'],c['coordinate_status'],None,None,c['entrance_status'],c['membership_status'],
                          c['maps_url'],c['photos_url'],c['photos_status'],c['street_view_url'],c['street_view_status'],c.get('official_url'),
                          *[ref[key] for key in ['giris','cephe','teras','tezgah','oturma','mobilya','aydinlatma','dekor']],
                          ' | '.join(c['missing_shots']),' | '.join(s['url'] for s in c['sources']),c['notes'],c['alias_of']])
with (ROOT/'sokak_objeleri.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['id','tur','enlem','boylam','en_m','boy_m','yukseklik_m','agac_turu','tac_capi_m','boyut_durumu','kaynak','dogrulama_durumu','net_gecis_etkisi'])
    for obj in mapped_objects:
        x,_,z=obj['position'];lon,lat=TO_GEO.transform(x,-z)
        out.writerow([obj['id'],obj['type'],lat,lon,None,None,None,'tür belirsiz',None,'olculmedi',obj['source']['url'],'OSM_saha_teyidi_yok','bilinmiyor'])
print(json.dumps({'layers':dict(layer_counts), 'roads':len(ROADS),'buildings':len(BUILDINGS),
                  'inside_cafe_pois':len(inside),'preview_walk_m':route['technical_preview']['length_m'],
                  'real_route_status':route['status']}, ensure_ascii=False))
