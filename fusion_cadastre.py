# Fusionne les 54 feuilles DXF du cadastre de Carpentras en un seul fichier.
# FME sature la memoire si on lui donne les 54 fichiers d'un coup, on les
# regroupe donc d'abord ici. Necessite geopandas et pyogrio.
#   conda install -c conda-forge geopandas pyogrio
import glob, os
import pandas as pd
import geopandas as gpd

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "raw")
files = sorted(glob.glob(os.path.join(RAW, "*.DXF")))
print(str(len(files)) + " feuilles a fusionner")

parts = []
for i, f in enumerate(files, 1):
    g = gpd.read_file(f, engine="pyogrio")
    keep = [c for c in ["Layer", "Text", "geometry"] if c in g.columns]
    parts.append(g[keep])
    if i % 15 == 0 or i == len(files):
        print("  lues " + str(i) + "/" + str(len(files)))

merged = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry="geometry")
out = os.path.join(RAW, "cadastre_carpentras.dxf")
merged.to_file(out, driver="DXF", engine="pyogrio")
print("Ecrit " + out + ", " + str(len(merged)) + " entites")
