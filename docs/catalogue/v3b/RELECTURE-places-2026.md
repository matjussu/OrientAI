# Relecture du rapprochement des 204 INF avec les places 2026 (18/11/2026)

Script : `mesures/m6_places_admission.py`, sortie `m6_places_admission.json`, champ `detail`.

Le rapprochement est fait **par école**, avec le nom qu'InserSup donne à chaque INF du BO n° 28 (deux mots les moins
communs du nom). Cela marche pour 74 INF sur les 123 qu'InserSup nomme. Les 49 restants viennent de 23 noms d'écoles
qui ne se retrouvent pas par leur nom long : les places 2026 écrivent l'école par son sigle ou son nom d'usage. Chacun
des 23 a été cherché à la main dans le texte des places, puis le motif relu a été écrit dans le script
(`SIGLES_RELUS`) pour que le compte se rejoue.

| Nom InserSup | Motif relu | Dans les places 2026 |
|---|---|---|
| Burgundy School of Business | BSB, Burgundy | oui (BSB, ESC Dijon-Bourgogne) |
| EM Lyon Business School | emlyon | oui |
| École supérieure de commerce d'Amiens Picardie | Amiens | oui (2 lignes, nom de ville : à relire diplôme par diplôme) |
| European Business School Paris | EBS | oui |
| GEM Alpine Business School | GEM | oui |
| INISUP | INISUP, Brive | oui |
| Institut supérieur de gestion de Paris | ISG | oui |
| Institut catholique de Lyon | ESDES, UCLy | oui (ESDES) |
| Institut d'économie scientifique et de gestion | IÉSEG | oui |
| Institut des études économiques et commerciales de Paris | INSEEC | oui |
| Institut européen d'administration des affaires | INSEAD | oui |
| Institut supérieur des sciences, techniques et économie commerciale de Paris | ISTEC | oui |
| Institut supérieur du commerce de Paris | ISC | oui |
| Paris School of Business | PSB | oui |
| Pôle universitaire Léonard-de-Vinci | EMLV, Léonard | oui (EMLV) |
| École de commerce et de gestion Centrest | Centre Est | oui |
| École de commerce européenne Bordeaux | ECE | oui |
| École des hautes études commerciales du nord | EDHEC | oui |
| École supérieure des sciences économiques et commerciales | ESSEC | oui |
| École supérieure des technologies et des affaires de Belfort | ESTA, Belfort | oui |
| École supérieure du commerce extérieur | ESCE | oui |
| EGC du Pacifique Sud | Pacifique | **non** |
| Institut international de commerce et de distribution de Paris | (aucun sigle trouvé) | **non** (2 INF) |

Résultat : 120 INF sur 123 ont leur **école** dans les places 2026, et 3 n'y sont pas. Les 81 INF du BO n° 28 absents
d'InserSup n'ont pas de nom par cette voie et ne sont pas mesurés.

Limites : la présence de l'école ne dit pas que **ce diplôme** a des places publiées. Les places sont données par
programme (PGE, bachelor, diplôme nommé), pas par INF. Un nom de ville (« Amiens », « Belfort ») peut aussi être une
adresse.
