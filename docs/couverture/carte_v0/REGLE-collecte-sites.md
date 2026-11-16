# Règle de collecte des sites d'établissements (proposition, à valider par Matteo)

Carte v0, ordre 2026-11-16-1135. Aucune collecte n'est faite dans cette vague : cette règle passe d'abord.
Elle est tirée de l'incident de Dauphine du 22/10/2026 (`docs/universites/dauphine/RAPPORT-cartographie-dauphine.md`,
section 12 ; trace `incident_robots_2026-10-22.json`).

## Ce qui s'est passé le 22/10, mesuré

- 1 814 requêtes envoyées à dauphine.psl.eu en un après-midi, à 1 par seconde au plus.
- **212 requêtes dans une zone interdite par robots.txt** (`Disallow: /formations/detail-de-lue/*`), de 12:50:27 à
  12:54:05 UTC. Cause : `urllib.robotparser`, de la bibliothèque standard, lit le joker `*` comme un caractère. Le test
  du collecteur écrivait la règle sans joker : il restait vert sans rien prouver.
- **589 requêtes en double** (pages déjà en cache sous https, redemandées en http).
- Un user-agent qui portait une adresse électronique personnelle jusqu'au premier arrêt.
- Arrêt à la main, par PID, sur relecture de l'index : rien n'arrêtait la collecte de lui-même.

## La règle

**R1. Le collecteur commun, et lui seul.** Toute collecte passe par `scripts/universites/collecte.py` (état après
l'incident). Aucun `requests.get` ni `curl` ad hoc sur un site d'établissement, y compris pour une sonde.

**R2. robots.txt selon la RFC 9309**, jokers `*` et `$` compris, la règle la plus longue l'emporte. Le robots.txt est
relu au début de chaque passe et gardé avec son sha256. Le test du collecteur tourne sur une **copie octet pour octet
du robots.txt servi**, jamais sur une règle réécrite à la main.

**R3. Une passe à blanc avant chaque passe réelle** (`--a-blanc`) : la liste des URL qui seraient demandées, le compte
des interdites (qui doit être 0), contrôlé une seconde fois par un contrôle indépendant sur les préfixes `Disallow`.
**État relu le 16/11** : la passe à blanc existe dans `dauphine_collecter.py`, pas dans `collecte.py` ; elle est à
remonter dans le collecteur commun avant le deuxième site.

**R4. Cadence et volume bornés par le code.**
- 1 requête par seconde au plus, et 1 seul site à la fois.
- Un **budget par passe** : 1,2 fois le nombre d'URL du sitemap dans le périmètre. Au-delà, le collecteur s'arrête
  de lui-même (`BudgetDepasse`).
- Les URL sont normalisées (https, sans « / » final ni fragment) avant la lecture du cache : jamais deux fois la même
  page.

**R5. Identité honnête et anonyme** : user-agent `OrientAI-cartographie/<version> (+https://clairiere.eu)`. Jamais
d'adresse ni de nom de personne.

**R6. Périmètre écrit avant la passe** : les préfixes d'URL autorisés (par exemple `/formations/` sans le doctorat),
tirés du sitemap. Rien hors sitemap sauf les liens trouvés dans le périmètre.

**R7. Licence, établissement par établissement.**
- Établissement **public** : ses pages sont des informations publiques au sens du CRPA. Statut en base
  `ouverte_info_publique`, `licence_etablie = 0`, tant qu'aucun texte de l'établissement ne le confirme. C'est le statut
  choisi pour Dauphine (décision U8 = A, Matteo 13835). **Supposé** : non validé par un juriste.
- Établissement **privé** : aucune réutilisation sans mention de licence ou accord écrit. Si l'on collecte quand même,
  c'est pour relever des **faits** (capacité, coût, rythme), jamais pour recopier un texte ; chaque valeur s'affiche
  « selon l'école ». **À trancher par Matteo** avant la première école privée.
- Les mentions légales et les conditions d'utilisation de chaque site sont lues et gardées (URL, date, sha256) avant la
  première requête de collecte. Si elles interdisent l'extraction, on ne collecte pas.

**R8. Arrêt de soi-même, et trace.** Le collecteur écrit un index (URL, URL finale, statut, date UTC, sha256). Une
erreur 429 ou 503, ou plus de 5 % d'erreurs sur 100 requêtes, arrête la passe. Tout écart à R2-R6 constaté après coup
est déclaré comme incident, avec sa trace et sans le contenu. **État relu le 16/11** : l'arrêt sur 429, 503 ou taux
d'erreur n'existe pas encore dans `collecte.py` (aucune occurrence) ; il est à écrire, avec son levier, avant le
deuxième site.

**R9. Chaque garde a son levier de sabotage** (`ORIENTIA_SABOTAGE_COLLECTE=robots|cadence|normalisation|budget`),
et son test doit rougir quand on la casse (règle 9 de Claudette).

## Ce que la règle coûte, par établissement (Dauphine, mesuré)

Dauphine : 983 pages lues, 903 URL dans le périmètre, donc au moins 16 minutes de requêtes à 1 par seconde (calculé),
et 0 USD de modèle. Le coût réel est ailleurs : la carte du site, l'inventaire champ par champ et le rattachement à la base sont
propres à chaque site (TYPO3 chez Dauphine). **Supposé** : chaque nouvelle université demande son propre analyseur de
pages, donc du temps de code, pas seulement de la collecte. C'est ce qui borne la vague 2 (`PLAN-vagues.md`).
