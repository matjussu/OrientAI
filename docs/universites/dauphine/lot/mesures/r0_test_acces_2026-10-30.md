# R0, test d'accès (30/10/2026), base v2t, outils encore ceux de la v2s

Script : `scripts/universites/r0_test_acces.py`, au tour de Jarvis, 7,4 s, 251 Mo. Sortie :
`r0_test_acces_v2t_outils_v2s_2026-10-30.json`. Rang = position de la fiche attendue dans le résultat ; « - » = absente.

| Type (fiche) | trouver : intitulé | trouver : nom court | trouver : « c'est quoi X » | trouver : « X ça mène où » | chercher_formations | chercher_masters | lire_fiche |
|---|---|---|---|---|---|---|---|
| L2 grade licence, Mathématiques-Informatique (univ:df136697919) | 1 | **-** (« L2 MIDO ») | **-** | **-** | - (conception B) | - (conception B) | lue, 7 valeurs « selon l'université » |
| L3 grade licence, MIAGE (univ:d5f50495be4) | 1 | 1 | 1 | 1 | - (B) | - (B) | lue, 8 |
| M2 national, IASD (univ:d7ed030ed84) | 1 | 1 | 1 | 1 | - (B) | - (B) | lue, 9 |
| M1 grade master, Finance (univ:d4dd8ad0ceb) | 2 | 4 | 10 | 4 | - (B) | - (B) | lue, 8 |

Lecture :
- **Cases rouges : le sigle MIDO seulement** (3 formulations sur la L2). L'intitulé du site est « Mathématiques-Informatique » ;
  le sigle n'apparaît dans l'inventaire que deux fois, en passant (« département MIDO », « troisième année de licence MIDO »
  sur la page d'admission du M2 ISF). Aucune page lue ne dit quelle fiche est « la licence MIDO » : relier le sigle aux
  fiches serait un jugement, pas une donnée lue. Décision demandée (B332).
- M1 Finance : la fiche sort, parmi 12 à 18 candidats de Dauphine à égalité (« Finance » nomme plusieurs formations du
  site). C'est l'ambiguïté réelle de la question.
- `chercher_formations` et `chercher_masters` ne rendent aucune fiche `univ:`, comme voulu par la conception B (B329).
- `lire_fiche` rend déjà les valeurs `site_*` sous leur libellé « (selon l'université) », avec leur portée : aucun code
  n'est nécessaire pour la lecture.
- Témoin : `suites` psup:25821 rend 0 (outils de la v2s), et le contrôle psup:10001 rend 59.
