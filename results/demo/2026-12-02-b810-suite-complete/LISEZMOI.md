# Suite complète de B810, jouée en deux temps sur la même tête (02/12/2026)

Ordre 2026-12-02-1030. Lanceur `docs/catalogue/v3b/construction/suite_locale.sh`, un fichier par processus, sous
verrou, gardes du script actives (disque 10 240 Mo, mémoire 1 024 Mo, 300 Mo pour les tests de
`test_eco_gestion_lot1.py`). Tête e0a51a21 (branche fix/phrases-attente-b, `src_v2_sha` b7c935009469), base
06178b961537 et catalogue de `ref/train-verite-2026-12-01/`.

- `unites-du-lanceur.txt` : les 354 unités, sorties par le lanceur (`V3B_SUITE_LISTE_SEULE=1`), jamais tapées.
- Temps 1 (12h29-12h51) : `temps1-suite_locale.log`. 80 fichiers verts, 1 188 tests. Arrêt par la garde disque au
  81e, `tests/test_domaines.py` (C: à 9 995 Mo ; ses copies de base de 424 Mo s'accumulent), sans verdict pour lui.
- Temps 2 (12h59-14h40), après le rangement accordé par Matteo (16321) : `temps2-suite_locale.log`. Les 274 unités
  suivantes, de `tests/test_domaines.py` inclus à la fin ; 274 fichiers, 5 835 tests verts, 0 échec. Plus bas du
  disque pendant `test_domaines.py` : 11 065 Mo (825 Mo de marge).
- Contrôle par script : `temps1-unites.txt` + `temps2-unites.txt` = `unites-du-lanceur.txt`, dans l'ordre,
  intersection vide ; `temps1-unites.txt` = les 80 fichiers verts du journal du temps 1.
- Total : 354 unités, 7 023 tests verts, 0 échec.
