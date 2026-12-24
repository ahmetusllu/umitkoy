"""Independent geometric and provenance checks, not a field-survey certificate."""
from pathlib import Path
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pyproj import CRS, Transformer, Geod
from shapely import transform as map_transform
from shapely.geometry import shape, Point, LineString
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[1]
scene=json.loads((ROOT/'pilot_sahne.json').read_text())
geo=json.loads((ROOT/'bolge.geojson').read_text())
crs=CRS.from_proj4(scene['coordinate_system']['projection'])
project=Transformer.from_crs(4326,crs,always_xy=True)
origin=scene['coordinate_system']['origin_wgs84']
geod=Geod(ellps='WGS84')
checks=[]

def check(name,condition,details):
    checks.append({'name':name,'passed':bool(condition),'details':details})

features=geo['features']
check('every_feature_has_source',all(f['properties'].get('sources') for f in features),len(features))
ids=[f['id'] for f in features]
check('unique_feature_ids',len(ids)==len(set(ids)),len(ids))
check('all_located_geometries_valid',all(shape(f['geometry']).is_valid for f in features if f['geometry']),None)
boundary=next(f for f in features if f['id']=='bolge-siniri')
distances=[geod.inv(*origin,*p)[2] for p in boundary['geometry']['coordinates'][0]]
check('ellipsoidal_radius_50m',max(abs(d-50) for d in distances)<.00001,{'min_m':min(distances),'max_m':max(distances)})
circle=Point(0,0).buffer(50.00001,quad_segs=720)
outside=[]
for f in features:
    if f['geometry']:
        geom=map_transform(shape(f['geometry']),project.transform,interleaved=False)
        if not circle.covers(geom):outside.append(f['id'])
check('every_geometry_clipped_to_circle',not outside,outside)
for layer,expected in [('yol_ekseni',2),('bina_izi',9),('kafe_isletme_noktasi',1),('yesil_alan',1)]:
    actual=sum(f['properties']['layer']==layer for f in features)
    check('count_'+layer,actual==expected,actual)
check('no_discovery_coordinates_in_map',all(not str(f['id']).startswith(('bikavanoz','deluna')) for f in features),
      'Unlicensed discovery points are kept in inventory only')
check('actual_missing_dimensions_remain_null',all(r['measured_width_m'] is None for r in scene['roads']) and all(b['measured_height_m'] is None for b in scene['buildings']),None)
check('missing_door_is_not_validated',scene['pilot_cafe']['entrance']['world_position'] is None and scene['route']['door_anchor_validation']['status']=='not_run' and not scene['route']['continuous_street_to_interior_verified'],None)
check('no_invented_interior_area',scene['pilot_cafe']['interior']['floor_area_m2'] is None and scene['pilot_cafe']['interior']['geometry'] is None,None)
check('cut_road_ends_have_design_treatment',len(scene['boundary_treatments'])==3,len(scene['boundary_treatments']))

preview=scene['route']['technical_preview']
if preview['waypoints']:
    path=LineString([(x,-z) for x,y,z in preview['waypoints']])
    capsule=path.buffer(preview['capsule_radius_m'])
    buildings=unary_union([shape(b['geometry_xy']) for b in scene['buildings']])
    sidewalk=shape(next(d for d in scene['design_surfaces'] if d['id']=='design-sidewalk')['geometry_xy'])
    check('design_walk_capsule_clear_of_buildings',capsule.intersection(buildings).area<1e-9,{'radius_m':preview['capsule_radius_m'],'length_m':path.length})
    check('design_walk_capsule_inside_proposed_band',capsule.difference(sidewalk).area<1e-6,{'outside_area_m2':capsule.difference(sidewalk).area})
    check('scene_axis_mapping',all(abs(y-1.8)<1e-9 for x,y,z in preview['waypoints']),scene['coordinate_system']['axes'])
    positions=[path.interpolate(i/100*path.length) for i in range(101)]
    check('design_walk_101_sample_capsules',all(not p.buffer(.3).intersects(buildings) and circle.covers(p.buffer(.3)) for p in positions),101)

bam=scene['cafes'][0]
check('cafe_distance_consistent',abs(math.hypot(bam['position'][0],bam['position'][2])-bam['distance_to_center_m'])<.001,bam['distance_to_center_m'])
with (ROOT/'kafe_envanteri.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
check('six_inventory_records_not_six_confirmed_cafes',len(rows)==6,len(rows))
check('all_inventory_reference_categories_present',all(all(r.get(k) for k in ['giris_ref','cephe_ref','teras_ref','tezgah_ref','oturma_ref','mobilya_ref','aydinlatma_ref','dekor_ref','eksik_cekimler','kaynaklar']) for r in rows),None)
check('no_inventory_door_coordinates_fabricated',all(not r['giris_enlem'] and not r['giris_boylam'] for r in rows),None)
registry=json.loads((ROOT/'kaynaklar/kaynak_kaydi.json').read_text())
check('snapshot_sha256',hashlib.sha256((ROOT/'kaynaklar/osm_map.osm').read_bytes()).hexdigest()==registry['snapshot_sha256'],registry['snapshot_sha256'])
required=['bolge.geojson','bolge_plani.svg','kafe_envanteri.csv','pilot_sahne.json','inceleme.md','krokiler/BAM_olceksiz_taslak.svg','web/index.html']
check('required_files_exist',all((ROOT/name).exists() for name in required),required)
report={'checked_at':datetime.now(timezone.utc).isoformat(),'checks':checks,
        'passed':all(c['passed'] for c in checks),'checks_count':len(checks),
        'field_verified':False,'real_door_to_interior_route_verified':False,
        'scope':'Saved map geometry, provenance and design-preview collision checks only; no claim of surveyed streets or verified cafe access'}
(ROOT/'dogrulama/geometri.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
for c in checks:print(('PASS' if c['passed'] else 'FAIL'),c['name'],json.dumps(c['details'],ensure_ascii=False))
raise SystemExit(0 if report['passed'] else 1)
