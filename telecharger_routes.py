# Telecharge TOUT le reseau de voirie de Carpentras depuis la BD TOPO de l'IGN.
# Il interroge le service WFS en paginant, pour depasser la limite de 5000
# objets par reponse qui nous bloquait dans FME.
# Produit data/processed/routes_carpentras.gpkg, en Lambert 93 EPSG 2154.
# Necessite requests et geopandas.
#   conda install -c conda-forge geopandas requests
import os
import requests
import geopandas as gpd

WFS = "https://data.geopf.fr/wfs/ows"
INSEE = "84031"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "processed")
os.makedirs(OUT, exist_ok=True)


def get_features(typename, bbox=None, cql=None, start=0, count=5000):
    params = {
        "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
        "TYPENAMES": typename, "OUTPUTFORMAT": "application/json",
        "SRSNAME": "EPSG:2154", "COUNT": count, "STARTINDEX": start,
    }
    if bbox:
        params["BBOX"] = bbox + ",EPSG:2154"
    if cql:
        params["CQL_FILTER"] = cql
    r = requests.get(WFS, params=params, timeout=180)
    r.raise_for_status()
    return r.json().get("features", [])


# 1. Contour de la commune, pour connaitre son emprise et pour decouper
print("Lecture du contour de Carpentras...")
cf = get_features("BDTOPO_V3:commune", cql="code_insee='%s'" % INSEE)
commune = gpd.GeoDataFrame.from_features(cf, crs="EPSG:2154")
minx, miny, maxx, maxy = commune.total_bounds
bbox = "%f,%f,%f,%f" % (minx, miny, maxx, maxy)
print("Emprise de la commune:", bbox)

# 2. Toutes les routes dans l'emprise, en paginant par paquets de 5000
feats, start = [], 0
while True:
    page = get_features("BDTOPO_V3:troncon_de_route", bbox=bbox, start=start)
    feats += page
    print("  depuis l'indice", start, "recu", len(page), "troncons")
    if len(page) < 5000:
        break
    start += 5000

routes = gpd.GeoDataFrame.from_features(feats, crs="EPSG:2154")
print(len(routes), "troncons dans l'emprise rectangulaire")

# 3. Decouper exactement sur le contour de la commune
routes = gpd.clip(routes, commune)
print(len(routes), "troncons a l'interieur de Carpentras")

out = os.path.join(OUT, "routes_carpentras.gpkg")
if os.path.exists(out):
    os.remove(out)
routes.to_file(out, driver="GPKG")
print("Ecrit:", out)
