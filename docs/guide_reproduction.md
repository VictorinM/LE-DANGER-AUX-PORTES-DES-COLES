# Fiche guide, refaire le projet pas à pas

Ce guide permet de reconstruire entièrement le projet dans FME. Il détaille chaque source, chaque transformateur et chaque réglage.

## Prérequis

- FME Form 2024.2 ou plus.
- Python avec les paquets geopandas et pyogrio, pour consolider le cadastre.
- Une connexion internet, pour le WFS et l'API.
- Système de travail, Lambert 93, EPSG 2154.

## Étape 0, le dossier

Créer le dossier du projet avec cette structure.
- data/raw, les données brutes téléchargées.
- data/processed, les données produites.
- fme, le workspace FME.
- docs, la documentation.

## Étape 1, source 1, le cadastre DXF

### Télécharger
Sur cadastre.data.gouv.fr, format DXF-PCI, par feuille, département 84, commune Carpentras 84031. On obtient 54 feuilles. Le script telecharger_cadastre.py, à la racine du projet, télécharge et décompresse les 54 feuilles directement dans data/raw.

### Consolider
FME sature la mémoire si on lui donne les 54 feuilles d'un coup. On les fusionne donc en un seul fichier avec le script fusion_cadastre.py, à la racine du projet. Il produit data/raw/cadastre_carpentras.dxf, qui contient toutes les couches.

### Lire dans FME
- Readers, Add Reader, format Autodesk AutoCAD DWG/DXF.
- Dataset, le fichier unique cadastre_carpentras.dxf.
- Coord System, EPSG:2154.
- Workflow Options, Individual Feature Types.
- Dans Select Feature Types, décocher Select all, puis garder seulement 1PARCELLE, 1ZONCOMM, 3BATIDUR, 3BATILEGER.

### Transformer
- GeometryCoercer, sur la sortie 3BATIDUR. Geometry Type, fme_polygon. Transforme les contours fermés du bâti en vrais polygones.

## Étape 2, source 2, la BD TOPO en WFS

- Readers, Add Reader, format OGC WFS (Web Feature Service).
- Dataset, https://data.geopf.fr/wfs/ows.
- Dans Parameters, WFS Connection, WFS Version 2.0.0.
- Constraints, Max Features 50000, Count 5000. Le serveur plafonne à 5000 par réponse, le Count force la lecture par lots.
- Feature Types, cocher BDTOPO_V3_troncon_de_route et BDTOPO_V3_commune.
- Use Search Envelope, cocher, et saisir l'emprise de la zone agglomérée. Minimum X 862000, Minimum Y 6329000, Maximum X 866000, Maximum Y 6333000. Search Envelope Coordinate System, EPSG:2154.
- Important, la donnée arrive en WGS84. Mettre le Coord System du lecteur sur EPSG:4326, sinon FME l'étiquette à tort en Lambert 93.

### Transformer
- Reprojector, sur les routes. Source EPSG:4326, Destination EPSG:2154.
- Tester, sur la commune. Left Value code_insee, Operator égal, Right Value 84031.
- Reprojector_2, sur la commune filtrée. Source EPSG:4326, Destination EPSG:2154.

## Étape 3, source 3, les écoles en API

- Creator, génère un objet pour déclencher la requête.
- HTTPCaller, relié au Creator. HTTP Method GET. Request URL, l'API de l'annuaire éducation filtrée sur la commune.
  https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-annuaire-education/records?where=code_commune%3D%2284031%22&limit=100
  La réponse va dans l'attribut _response_body.
- JSONFragmenter, relié au HTTPCaller. JSON Document, _response_body. JSON Query, json["results"][*]. Flatten Query Result into Attributes, Yes. Exposer nom_etablissement, type_etablissement, latitude, longitude.
- VertexCreator, X Value longitude, Y Value latitude, Coordinate System EPSG:4326.
- Reprojector_3, Source EPSG:4326, Destination EPSG:2154.

## Étape 4, source 4, les accidents en CSV

- Télécharger sur data.gouv.fr, base des accidents corporels de l'ONISR, les fichiers Caract_2024 et Caract_2025. Les mettre dans data/raw sous caract-2024.csv et caract-2025.csv.
- Readers, Add Reader, format CSV. Dataset, les deux fichiers. Delimiter Character, auto, FME détecte le point virgule. Grâce à la langue française du système, FME lit aussi la virgule décimale.
- Laisser lat en y_coordinate et long en x_coordinate, FME crée alors un point par ligne. Coord System du lecteur, EPSG:4326.
- Tester_2, Left Value com, Operator égal, Right Value 84031.
- Reprojector_4, Source EPSG:4326, Destination EPSG:2154.

## Étape 5, l'analyse

- Bufferer, sur les écoles reprojetées. Buffer Distance 300. Crée les zones de marche.
- PointOnAreaOverlayer. Area, les zones scolaires du Bufferer. Point, les accidents reprojetés. Chaque accident reçoit l'attribut _overlaps.
- Tester_3, sur la sortie Point. Left Value _overlaps, Operator supérieur ou égal, Right Value 1. Passed, les 37 accidents proches d'une école.
- Bufferer_2, sur ces 37 accidents. Buffer Distance 30.
- SpatialFilter_2. Filter, les zones d'accidents du Bufferer_2. Candidate, les routes reprojetées. Filter Type Multiple Filters, Pass Criteria Pass Against One Filter, Spatial Predicate Intersects. Passed, les 132 tronçons prioritaires.
- Bufferer_3, sur les 132 tronçons. Buffer Distance 25.
- SpatialFilter_3. Filter, les couloirs du Bufferer_3. Candidate, le bâti en polygones du GeometryCoercer. Mêmes réglages. Passed, les 938 bâtiments riverains.
- LengthCalculator, sur les 132 tronçons. Ajoute _length en mètres.
- StatisticsCalculator, sur la sortie du LengthCalculator. Attribute _length, cocher Sum, Total Count, Mean. Donne la longueur totale, 8,7 km.

## Étape 6, la vérification de densité

- SpatialFilter. Filter, les zones scolaires de 300 mètres du Bufferer. Candidate, toutes les routes reprojetées. Passed 1843, routes dans les zones. Failed 1951, routes hors zones.
- LengthCalculator_2 plus StatisticsCalculator_2, sur Passed. Longueur dedans, 114,4 km.
- LengthCalculator_3 plus StatisticsCalculator_3, sur Failed. Longueur dehors, 172,7 km.
- Densité, dedans 37 sur 114,4 égale 0,32 accident par km, dehors 71 sur 172,7 égale 0,41. Les écoles ne sont pas les zones les plus denses.

## Liste complète des transformateurs utilisés

1. GeometryCoercer, bâti en polygones.
2. Tester, commune Carpentras.
3. Reprojector_2, commune en Lambert 93.
4. Reprojector, routes en Lambert 93.
5. Creator, déclencheur de l'API.
6. HTTPCaller, requête de l'API écoles.
7. JSONFragmenter, découpage du JSON en 42 écoles.
8. VertexCreator, écoles en points.
9. Reprojector_3, écoles en Lambert 93.
10. Tester_2, accidents de Carpentras.
11. Reprojector_4, accidents en Lambert 93.
12. Bufferer, zones de marche de 300 mètres.
13. PointOnAreaOverlayer, accidents croisés aux zones scolaires.
14. Tester_3, accidents proches d'une école.
15. Bufferer_2, zones de 30 mètres autour des accidents.
16. SpatialFilter_2, tronçons prioritaires.
17. Bufferer_3, couloirs de 25 mètres le long des tronçons.
18. SpatialFilter_3, bâtiments riverains.
19. LengthCalculator, longueur des tronçons prioritaires.
20. StatisticsCalculator, somme des longueurs.
21. SpatialFilter, routes dedans et hors zones scolaires.
22. LengthCalculator_2 et StatisticsCalculator_2, longueur dedans.
23. LengthCalculator_3 et StatisticsCalculator_3, longueur dehors.

## Pièges rencontrés et solutions

- 54 fichiers DXF, saturation mémoire de FME. Solution, consolider en un seul DXF avec Python avant de lire dans FME.
- WFS, coupure à 5000 objets, et les deux couches demandées ensemble donnaient une commune vide. Solution, WFS 2.0.0 avec un Count de 5000, et resserrer l'emprise sur la zone agglomérée.
- WFS, données reçues en WGS84 mais étiquetées à tort en Lambert 93 par FME. Solution, Coord System du lecteur sur EPSG:4326, puis Reprojector.
- CSV, virgule décimale française. FME l'a gérée seule grâce à la langue du système.
- Indicateur de densité, vérifié honnêtement, les abords d'écoles ne sont pas les plus denses. La priorité tient sur l'exposition, pas sur la densité.
