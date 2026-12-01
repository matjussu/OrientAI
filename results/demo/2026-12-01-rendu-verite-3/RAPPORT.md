# Lot rendu vérité 3 : B794 et B795

Ordre 2026-12-01-0010 (Claudette 2), nuit du 01/12. Branche `feat/rendu-verite-3` partie du train
`origin/train/verite-2026-12-01` (099e6ff8), sans PR. Rien dans le train ni dans `clairiere/moteur`, aucun appel payant.
Base de toutes les mesures : celle du train, 06178b961537.

Origine : l'éclaireur du train complet (`results/demo/2026-12-01-eclaireur-train-verite/LECTURE.md`, branche
feat/consigne-v12, eb21d6e6) : B771 ne tient pas (P2), B772 a un trou (T-B490).

## B794 (B771 rouvert) : la voie d'une ligne de SCEI est dans son nom

**Défaut.** P2 : la sortie de `suites` portait « ECOLE POLYTECHNIQUE Info. 89 (1,9 %) [1 des 3 lignes « ECOLE
POLYTECHNIQUE » de SCEI en MP : pas son total] » ; le modèle a écrit « École Polytechnique (89) ». La marque à côté du
nom a été retirée en résumant.

**Forme retenue.** La voie entre dans le nom de la ligne, et la marque disparaît :

| | Train (099e6ff8) | Branche |
|---|---|---|
| X en MP | `ECOLE POLYTECHNIQUE Info. 89 (1,9 %) [1 des 3 lignes « ECOLE POLYTECHNIQUE » de SCEI en MP : pas son total]` | `ECOLE POLYTECHNIQUE, voie Info. : 89 (1,9 %)` |
| ligne à libellé | `Grenoble INP - ENSIMAG 107 (2,3 %) [1 des 7 lignes « Grenoble INP » de SCEI en MP : pas son total]` | `Grenoble INP - ENSIMAG : 107 (2,3 %)` |
| ligne à nom nu | `Centrale Lyon 109 (2,4 %) [1 des 5 lignes « Centrale Lyon » de SCEI en MP : pas son total]` | `Centrale Lyon : 109 (2,4 %)` |
| école à une ligne | `ENSICAEN Mat. et Chimie 3` | `ENSICAEN Mat. et Chimie : 3` |

Règle : quand SCEI donne la voie par une abréviation collée au nom de l'école (« Info. », « P&SI », « MP »), et que
l'école a d'autres lignes dans la 2e année, la ligne s'appelle « <école>, voie <abréviation> ». Toutes les lignes
s'écrivent « nom : N », pour que la fin du nom se voie.

**Mesure (01/12, `prepas_scei_2026.json`, par script) :** 56 lignes servies dans les 9 distributions ; 25 sont la seule
ligne de leur école ; 31 sont d'une école à plusieurs lignes, dont :
- 1 porte une abréviation de voie et est renommée : l'X en MP, 89 des 166 intégrés de ses lignes ;
- 24 ont déjà leur libellé distinctif dans le nom (après un tiret ou entre parenthèses) et le gardent ;
- 6 ont le nom nu de l'école, sans libellé à donner : Centrale Lyon en MP (109 sur 118, 92 %), Centrale Nantes en MP
  et en PSI (99 %), TELECOM Paris en MPI (98 %), l'X en PC (100 %), Centrale Méditerranée en PC (99 %).

**Ce que la forme ne règle pas.**
- Les 24 lignes à libellé (« Grenoble INP - ENSIMAG », « ESTP - campus de Cachan ») peuvent encore être réduites au
  nom de l'école par le modèle (« ESTP (89) » pour 89 sur 101). Rien ne l'a montré, et la marque de B771, qui le
  couvrait, a été retirée. Supposé moins probable qu'avec une abréviation (le libellé est fait de mots), non mesuré.
- Les 6 lignes à nom nu disent leur nombre sous le nom de l'école ; l'écart avec le total des lignes de l'école va de 0
  à 8 % (Centrale Lyon). Accepté par mesure, pas corrigé.
- Une passe seulement montrera si le modèle garde « voie Info. » : rien n'est mesuré avant le rejeu payant de Jarvis.
- La ligne des regroupements et l'enregistrement de la source gardent les noms de SCEI tels quels.

**Preuve.** Test rouge sur le train (sortie du train relue, sans voie dans le nom), vert sur la branche ; levier
`prepa_distribution_lignes_nues` (nom de SCEI tel quel) : le test rougit. Commit e03aa446.

## B795 (B772 étendu) : un chiffre de la page officielle existe à la source

**Défaut.** T-B490 (psup:11817) : « Répartition des admis, bac général : non disponible (session 2025, chiffre publié sur
la page officielle de la formation, pas encore repris ici) » ; le modèle a écrit « le BTS MCO du lycée AMEP ne publie pas
la répartition de ses admis par type de bac ». Le correctif de B772 avait laissé cette raison de côté, en la croyant non
ambiguë : non mesuré, démenti par le premier tour qui l'exerçait.

**Texte exact, à la relecture de Jarvis.** La ligne ne commence plus par « non disponible » :

| Raison de la base | Avant (train) | Après (branche) |
|---|---|---|
| `chiffre publié sur la page officielle de la formation, pas encore repris ici` | `- Répartition des admis, bac général : non disponible (session 2025, chiffre publié sur la page officielle de la formation, pas encore repris ici)` | `- Répartition des admis, bac général : à lire sur la page officielle de la formation (session 2025) : le chiffre y est publié, c'est nous qui ne l'avons pas encore repris` |
| `page officielle de la formation pas encore reprise ici` (champs texte) | `- Fiche publique de la session en cours : non disponible (session 2026, page officielle de la formation pas encore reprise ici)` | `- Fiche publique de la session en cours : à lire sur la page officielle de la formation (session 2026) : nous ne l'avons pas encore reprise ici` |

À côté d'une session disponible (capacité d'un master) : `- Capacité d'accueil : à lire sur la page officielle de la
formation (session 2026) : le chiffre y est publié, c'est nous qui ne l'avons pas encore repris ; 26 places (session
2025 ; ...)`.

La forme texte ne dit pas que la page existe : la base ne l'a pas lue. Les deux raisons sont reconnues par égalité avec
les constantes qui les écrivent (`src/collect/base_etape_c.py`), et un test les compare.

**« Le chiffre y est publié » : sur quoi.** La base n'a pas lu ces pages ; l'affirmation vient de la page des fiches de
même espace déjà relevées. Mesure du 01/12, champ par champ, valeur disponible contre « la page publique n'affiche pas
ce chiffre » :

| Champ | Pages relevées : affiché / non affiché | Valeurs à page non relevée |
|---|---|---|
| répartition des admis (4 champs) | 2 788 / 16 chacun | 10 412 chacun |
| candidats ayant choisi d'intégrer | 2 788 / 16 | 10 412 |
| candidats ayant pu recevoir une proposition | 2 800 / 4 | 10 412 |
| places de l'année en cours | 3 190 / 0 | 22 139 |
| vœux confirmés de l'année en cours | 2 804 / 0 | 11 290 |
| capacité d'accueil (MonMaster 2026) | 398 / 0 | 7 687 |
| candidats ayant postulé | 2 800 / 4 | 35 |
| **candidats classés : EXCLU** | **1 838 / 966** | 35 |

`candidats_classes` est exclu : le chiffre manque sur un tiers des pages relevées, « y est publié » n'y tiendrait pas.
Ses 35 valeurs gardent la raison de la base (qui, elle, l'affirme : à revoir dans la base, hors de ce lot).

**Compte par champ et par raison, toutes les valeurs non disponibles de la base** (`raisons.py`, détail dans
`raisons.txt`) :

| Classe | Valeurs | Couples champ-raison | Ce qu'en fait le rendu |
|---|---|---|---|
| 1. page officielle pas encore reprise | 133 499 | 13 | B795 : texte ci-dessus |
| 2. réserve de B772 (coût, deux champs santé) | 12 598 | 12 | inchangé (« ce n'est pas la preuve que... ») |
| 3. « sur les pages consultées » (santé) | 232 | 2 | écartée, voir plus bas |
| 4. page non reprise, exclue par mesure | 35 | 1 | `candidats_classes`, inchangé |
| 5. l'éditeur nommé ne publie pas (InserJeunes, InserSup, Onisep, Parcoursup, « la page publique n'affiche pas ») | 19 387 | 91 | écartée, voir plus bas |
| 6. rattachement manqué de notre côté (« aucune ligne InserJeunes trouvée », « établissement non identifié », « impossible de dire lequel »...) | 3 263 | 20 | écartée, voir plus bas |
| 7. aucun chiffre à la source pour cette formation ou cette session (formation nouvelle, absente d'un millésime, pas de dénominateur, master en alternance...) | 98 998 | 167 | hors sujet |

Écartées, avec la raison, pour décision :
- **Classe 3** (« l'université ne publie pas de taux de passage sur les pages consultées », 223 ; capacités, 9) : la
  raison dit déjà l'absence de l'université, bornée aux pages consultées. La réserve de B772 y ferait une phrase
  contradictoire. Le risque est le même que B797 (la borne retirée par le modèle). Non traité, non mesuré au banc.
- **Classe 5** : la raison est vraie de l'éditeur nommé (InserJeunes ne diffuse pas ce taux). Le risque est que le
  modèle l'attribue à l'établissement. Rien ne l'a montré ; non traité.
- **Classe 6** : le manque est de notre côté, mais rien ne dit que le chiffre existe à la source ; la réserve de B772
  (« ce n'est pas la preuve que... ») y conviendrait. 3 263 valeurs, toutes sur `insertion`. Non traité : à décider.

**Hors de ce lot.** `comparer` rend les mêmes raisons par « [i] non disponible (raison) » sans ce traitement (comme
B792 pour le coût). Le prompt n'est pas touché.

**Preuve.** Test rouge sur le train, vert sur la branche ; levier `page_non_reprise_avant` (la ligne d'avant) : le test
rougit. Test d'égalité des raisons avec la base. Commit b6696b6f.

## Rejeu gratuit, avant et après

`rejeu.py`, hors ligne, depuis des copies `git archive` (chemins de l'image : `src`, `docs/cerveau`, `data/procedures`,
`data/processed`), base 06178b961537. Témoin du rejeu : la ligne de distribution en MP et la ligne de répartition par
bac rejouées sur le train sont identiques à l'octet à celles des preuves de l'éclaireur (`P2__t1.txt:52`,
`T-B490__t1.txt:32`).

Après : copie de b6696b6f. `rejeu_avant.txt`, `rejeu_apres.txt`, `rejeu.diff` : **23 lignes changées, toutes
attendues** : les distributions de MP, PSI et MPI de P2 (B794 : « nom : N », marque retirée, « ECOLE POLYTECHNIQUE,
voie Info. : 89 (1,9 %) ») ; 20 lignes de B795 sur les quatre fiches de `lire_fiche` (T-B490, le master, la fiche santé,
la fiche témoin de l'exclusion). « Candidats classés » de psup:15306 garde la raison de la base (exclusion). « non
disponible » passe de 70 à 50 occurrences dans les sorties rejouées.

## Tests ciblés (pas de suite complète, pas de C6)

- B794, commit e03aa446 : `test_prepas`, `test_prepas_lot_a`, `test_train_verite`, `test_rendu_verite_2`,
  `test_rendu_verite_3` (les tests de la chaîne des prépas et de son rendu) : **164 verts, 1 ignoré**.
- B795, commit b6696b6f : les **42 fichiers** de tests qui appellent `lire_fiche` ou citent ces raisons ou le jargon
  (liste tirée par `grep`, toute sortie de `lire_fiche` peut changer) : **1 057 verts, 38 ignorés, 1 échec**, 41 min
  sous le verrou lourd. L'échec : `test_relecture_v3b::test_p5_detail_garde_la_session` figeait « non disponible
  (session 2026, » ; sa garantie (la session reste dite) tient, l'assertion est adaptée à la nouvelle forme. Elle
  rougit sans le millésime, relu hors du test : la fixture `sabote` efface le levier posé de l'extérieur, et mon
  premier contrôle sous levier était donc aveugle (vert pour une mauvaise raison). Après adaptation : 3 tests P5 verts.
- Empreintes non touchées : `src_v2_sha` change (src/v2/prepas.py et src/v2/outils.py), `ATTENDU_V2X` (src/api/v2.py)
  et `docs/prod/empreintes_attendues.json` sont à recalculer sur l'arbre assemblé de la variante, comme au rendu 2.

## Ce qui reste ouvert

- B794 et B795 ne sont mesurés que hors ligne ; le rejeu payant (P2, T-B490) attend le signal de Jarvis.
- Classes écartées de B795 (pages consultées, éditeur nommé, rattachement manqué) et `comparer` : à décider.
- `candidats_classes` : la base affirme « chiffre publié » sur 35 valeurs que la mesure ne soutient pas.
