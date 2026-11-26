# Le danger aux portes des écoles

Projet personnel d'analyse géospatiale. Il croise quatre sources de données pour identifier, à Carpentras, les tronçons de voirie à sécuriser en priorité autour des écoles, là où des accidents corporels se produisent à proximité des établissements.

![Carte des cheminements prioritaires](qgis/accident_ecole_carpentras.png)

## La question

Chaque matin, des enfants marchent vers l'école. La sécurité de ces trajets est un enjeu humain et de mobilité. L'objectif de ce projet, repérer avec les données les secteurs où les accidents se concentrent près des écoles, pour orienter les diagnostics de sécurité.

## Les données, quatre sources et quatre méthodes d'accès

- Le cadastre, au format DXF, une donnée de CAO. Source, cadastre.data.gouv.fr.
- La BD TOPO de l'IGN, lue en direct par un service web WFS. Source, data.geopf.fr.
- Les écoles, via l'API de l'Éducation nationale, en JSON. Source, data.education.gouv.fr.
- Les accidents corporels, en CSV. Source, base ONISR sur data.gouv.fr.

## La méthode, avec FME

Toute la chaîne d'intégration et d'analyse est construite dans FME Form.

![Chaîne de traitement FME](docs/fme_workspace.png)

Les étapes principales.

- Lecture des quatre sources et reprojection en Lambert 93, EPSG 2154.
- Transformation du bâti du cadastre en polygones, avec le GeometryCoercer.
- Construction des écoles et des accidents en points.
- Zones de marche de 300 mètres autour des écoles, avec le Bufferer.
- Croisement des accidents et des zones, avec le PointOnAreaOverlayer.
- Sélection des tronçons de voirie concernés, avec le SpatialFilter.
- Mesure des longueurs, avec le LengthCalculator et le StatisticsCalculator.
- Chargement des résultats dans PostGIS.

Le détail complet est dans docs/documentation.md, et la marche à suivre pour tout refaire, avec la liste des 23 transformateurs, dans docs/guide_reproduction.md.

## Les résultats

- Un accident corporel sur trois à Carpentras survient à moins de 300 mètres d'une école.
- 37 accidents en deux ans dans ces périmètres.
- 132 tronçons de voirie concernés, 8,7 km.
- 938 bâtiments habités bordent ces tronçons.

Une vérification de densité montre que les abords des écoles ne sont pas les secteurs les plus accidentogènes de la commune. La priorité tient donc sur l'exposition, les enfants et les riverains présents sur ces rues, et non sur la seule fréquence des accidents. C'est une base de travail pour cibler les diagnostics de terrain plutôt que de traiter toute la ville.

## Les outils

FME Form 2024.2, PostgreSQL et PostGIS, ArcGIS Pro, QGIS, Python avec geopandas.

## Reproduire le projet

- telecharger_cadastre.py, télécharge les feuilles du cadastre de Carpentras.
- fusion_cadastre.py, fusionne les 54 feuilles en un seul fichier DXF.
- telecharger_routes.py, télécharge le réseau de voirie complet de la commune.
- docs/guide_reproduction.md, la fiche pas à pas, source par source et transformateur par transformateur.

La chaîne est pensée pour être réutilisable sur une autre commune française, à partir de ses données et de son code INSEE.

## Structure du dépôt

- fme, le workspace FME.
- docs, la documentation, la fiche de reproduction et les captures.
- qgis, les cartes produites.
- les scripts Python de téléchargement et de préparation.

## Auteure

Victorine Maximilienne Djetcheu Toko
Portfolio, portfolio-victorine-djetcheu.netlify.app
LinkedIn, linkedin.com/in/victorine-maximilienne-djetcheu-toko
GitHub, github.com/VictorinM
