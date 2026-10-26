# Banc de recette v2o (26/10) : verdict

**ÉCHEC sur D8** (REGLE.md de ce dossier, section 5 ; décision de Jarvis du 26/10 : verdict écrit tel quel).

- Joué : le banc vertical seul (79 tours, 0 erreur, code 5da9d893b4fe, L2 et L3 allumés, cerveau chez Mistral, date
  figée 2026-10-13), 5,451299 USD facturés. Lot v2 et juge **non joués** (décision de Jarvis, point (a) : le verdict
  était déjà acquis, et les secours auraient faussé D1).
- **D8** : 16 tours à l'échéance pour la v2o contre 2 pour la v2l (13/10), dont 10 secours « fiches » ou « vide » contre
  0. 11 des 16 sont causés par le plafond L3 (`point_etape_vertical.json`, tour par tour). D7 et D9 tenus (0 erreur de
  paramètres d'outil sur 399 appels).
- Suite : L3 éteint (`PLAFOND_ACTIF = False`, 7c91b6d4, BACKLOG B149) ; rejeu ciblé de la v2o-L2 contre la v2l :
  `../2026-10-26_rejeu_v2o_l2/`.
- Rien en prod.
