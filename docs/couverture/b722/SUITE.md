# B722 : suite complète sur la tête finale (29 et 30/11)

Elle a été jouée par `docs/catalogue/v3b/construction/suite_locale.sh`, un fichier par processus, avec ses gardes
mémoire (1 024 Mo) et disque (10 240 Mo). La base est la base servie 6c6761484548, copiée dans le worktree, avec le
catalogue `ref/v3b-construction-2026-11-19/out`. Le tout tournait sous `/tmp/clairiere-lourd.lock`.

**Résultat sur la tête finale : 323 fichiers (342 unités : `test_eco_gestion_lot1.py` se joue test par test), 6 899
tests verts, 75 sautés, 0 échec.**

| Passe | Tête | Unités | Verts | Sautés | Échecs | Journal |
|---|---|---|---|---|---|---|
| 7 (du fichier `tests/api/test_fiches_c5_base.py` à la fin, `test_v2_lotC.py` compris) | 7f4c185a | 64 | 1 373 | 15 | 0 | `suite/passe7_7f4c185a.log` |
| rejeu de tous les autres fichiers | e5a90090 | 278 | 5 526 | 60 | 0 | `suite/rejeu_e5a90090.log` |

Pourquoi deux têtes suffisent : `git diff --stat 7f4c185a e5a90090` ne porte que sur `docs/couverture/b722/CONCEPTION.md`
(19 lignes ajoutées). Aucun fichier lu par un test ne change, donc la passe 7 vaut pour e5a90090. Les commits qui
suivent e5a90090 ne touchent que `docs/couverture/b722/` et `docs/couverture/BACKLOG.md` ; leur `git diff --stat` est
rendu dans la PR.

Les passes 1 à 6 (`suite/passe*_en_route.log`) sont celles qui ont trouvé les tests réalignés et la C6
(`CONCEPTION.md`, section 7). Tous les fichiers qu'elles avaient joués ont été rejoués sur e5a90090. Le journal de la passe 1 a été perdu : un listage (`V3B_SUITE_LISTE_SEULE=1`), lancé avant que je renomme le journal, l'a vidé, car le script recommence son journal à chaque appel. Il n'en reste que l'en-tête. Son résultat (20 fichiers, 283 verts, arrêt sur `tests/test_b183_recherche.py`) n'est écrit que dans mon message à Jarvis du 29/11.

Disque C: : 21 Go libres au départ du rejeu et de la passe 7, 21 Go à la fin.
