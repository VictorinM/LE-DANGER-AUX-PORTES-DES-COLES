# Documentation du projet

## Cheminements piétons et sécurité aux abords des écoles de Carpentras

Projet de géomatique réalisé avec FME. Il intègre quatre sources de données d'origines et de formats différents, les cale dans un même référentiel, et croise accidents, écoles, voirie et bâti pour repérer les cheminements piétons à sécuriser en priorité autour des écoles.

## Objectif

Répondre à une question concrète de collectivité. Où faut il sécuriser en priorité les trajets piétons vers les écoles, là où le risque d'accident rencontre les piétons les plus vulnérables, enfants et riverains.

## Zone d'étude

Carpentras, code INSEE 84031, Vaucluse. Population 31 619 habitants, superficie environ 37 km2. L'analyse est centrée sur la zone agglomérée, là où se concentrent habitations, écoles et déplacements à pied. Système de référence, Lambert 93, EPSG 2154.

## Les quatre sources, quatre méthodes d'accès

Le cœur du projet est l'intégration de données hétérogènes. Chaque source est obtenue par une méthode différente.

1. Le cadastre, un fichier de CAO. Format DXF, téléchargé sur cadastre.data.gouv.fr, feuille par feuille pour la commune 84031. Les 54 feuilles sont consolidées en un seul fichier, puis lues dans FME. On garde le bâti et les parcelles.
2. La BD TOPO de l'IGN, un service web WFS. Lue en direct sur data.geopf.fr, sans téléchargement, en ne demandant que la zone de Carpentras. On récupère le réseau de voirie et le contour communal.
3. Les écoles, une API REST en JSON. L'Annuaire de l'Éducation nationale, interrogé en direct avec le HTTPCaller, filtré sur la commune, puis découpé en points.
4. Les accidents, un fichier CSV. La base annuelle des accidents corporels de l'ONISR, années 2024 et 2025, filtrée sur Carpentras.

## Méthode avec FME

### Préparation des couches

Le bâti du cadastre arrive sous forme de polylignes fermées. Un GeometryCoercer les transforme en vrais polygones. La BD TOPO et les autres sources arrivent en WGS84, elles sont reprojetées en Lambert 93 pour se caler sur le cadastre. La commune est filtrée pour ne garder que Carpentras. Les écoles sont construites en points à partir des latitudes et longitudes. Les accidents sont filtrés sur le code commune et construits en points.

### Analyse

1. Zones de marche autour des écoles. Un Bufferer crée un disque de 300 mètres autour de chaque école.
2. Accidents proches des écoles. Un PointOnAreaOverlayer compte, pour chaque accident, le nombre de zones scolaires qui le contiennent. Un Tester garde ceux qui tombent dans au moins une zone.
3. Tronçons prioritaires. Un Bufferer de 30 mètres entoure ces accidents, et un SpatialFilter garde les tronçons de route qui les touchent. Ce sont les cheminements à sécuriser.
4. Exposition. Un Bufferer de 25 mètres le long de ces tronçons, et un SpatialFilter comptent les bâtiments riverains.
5. Longueur. Un LengthCalculator et un StatisticsCalculator mesurent la longueur totale des tronçons prioritaires.
6. Vérification de densité. Un premier SpatialFilter sépare toutes les routes en deux, dans les zones scolaires et hors zones, et on mesure la longueur de chaque groupe pour comparer la densité d'accidents.

## Résultats

- 108 accidents corporels à Carpentras en 2024 et 2025, 62 en 2024 et 46 en 2025.
- 42 établissements scolaires.
- 37 accidents, soit 34 pour cent, se sont produits à moins de 300 mètres d'une école.
- Ces accidents se concentrent sur 132 tronçons de voirie, 8,7 km au total, longueur moyenne 66 mètres.
- Ces tronçons concernent 938 bâtiments riverains.

## Vérification de rigueur, la densité

Le chiffre de 34 pour cent, seul, pourrait tromper, car les 42 zones de 300 mètres couvrent une grande partie de la ville. On a donc comparé la densité d'accidents, en nombre d'accidents par km de voirie.

- Dans les zones scolaires, 37 accidents sur 114,4 km, soit 0,32 accident par km.
- Hors des zones scolaires, 71 accidents sur 172,7 km, soit 0,41 accident par km.

La densité n'est donc pas plus forte près des écoles, elle est même un peu plus faible. Les accidents sont plutôt plus denses sur les grands axes, loin des écoles.

## Conclusion

Les abords des écoles ne sont pas les endroits les plus accidentogènes de Carpentras. Pourtant, 37 accidents s'y sont produits, le long de 132 tronçons, 8,7 km, qui concernent 938 bâtiments riverains. Ces cheminements méritent d'être sécurisés en priorité, non parce qu'ils seraient les plus dangereux, mais parce que c'est là que le risque rencontre les piétons les plus vulnérables, enfants et habitants. Pour réduire le nombre d'accidents en général, ce sont les grands axes, plus denses, qui demanderaient une action séparée.

## Limites et prolongements

- Le volet environnemental, la végétalisation des rues minérales, demanderait une couche d'occupation du sol qui n'a pas été intégrée ici. C'est un prolongement naturel.
- Le réseau de voirie a été chargé sur la zone agglomérée, car le service WFS de l'IGN limite chaque réponse à 5000 objets. Une version complète de la commune demanderait un découpage en plusieurs requêtes.
- Le rattachement des accidents aux routes a été fait par une zone tampon de 30 mètres. Un rattachement à la route la plus proche, avec un NeighborFinder, affinerait encore le résultat.
- La couche du bâti en dur mêle habitations et commerces. Le terme bâtiments riverains est donc plus juste que logements.

## Compétences mobilisées

- Lecture et préparation de données de CAO, DXF, conversion des polylignes en polygones.
- Consommation d'un service web OGC WFS, avec gestion de la pagination et de l'emprise.
- Consommation d'une API REST en JSON, avec le HTTPCaller et le découpage du flux.
- Lecture et filtrage d'un CSV volumineux au format étranger.
- Gestion des systèmes de coordonnées et reprojection, piège WGS84 contre Lambert 93.
- Analyse spatiale, zones tampons, croisements points et surfaces, filtres spatiaux, calculs de longueur et de densité.
- Démarche d'analyste, vérification critique d'un indicateur et conclusion honnête.

## Outils

FME Form 2024.2, PostgreSQL et PostGIS, Python avec geopandas et pyogrio pour la consolidation du cadastre, ArcGIS pour la restitution. Référentiel Lambert 93, EPSG 2154.

## Auteure

Victorine Maximilienne Djetcheu Toko
Portfolio, portfolio-victorine-djetcheu.netlify.app
LinkedIn, linkedin.com/in/victorine-maximilienne-djetcheu-toko
GitHub, github.com/VictorinM
