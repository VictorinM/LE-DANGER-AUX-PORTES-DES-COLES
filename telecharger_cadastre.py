# Telecharge toutes les feuilles du cadastre DXF de Carpentras (84031)
# et extrait les fichiers .dxf dans data/raw.
import os, re, io, tarfile, urllib.request, ssl

BASE = "https://cadastre.data.gouv.fr/data/dgfip-pci-vecteur/2026-09-01/dxf/feuilles/84/84031/"
DEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "raw")
os.makedirs(DEST, exist_ok=True)

ctx = ssl.create_default_context()

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        return r.read()

print("Lecture de la liste des feuilles...")
html = get(BASE).decode("utf-8", "ignore")
noms = sorted(set(re.findall(r"dxf-84031[0-9A-Z]+\.tar\.bz2", html)))
print(str(len(noms)) + " feuilles trouvees")

n = 0
for i, nom in enumerate(noms, 1):
    data = get(BASE + nom)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2") as tar:
        for m in tar.getmembers():
            if m.name.lower().endswith(".dxf"):
                m.name = os.path.basename(m.name)
                tar.extract(m, DEST)
                n += 1
    print("  " + str(i) + "/" + str(len(noms)) + "  " + nom + " ok")

print("Termine. " + str(n) + " fichiers .dxf dans data/raw")
