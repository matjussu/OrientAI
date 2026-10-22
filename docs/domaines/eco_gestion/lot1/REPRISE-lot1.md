# Lot 1 éco-gestion : note de reprise (stand-by du 22/10/2026 au soir, reprise le week-end)

Ordre `2026-10-22-1450-claudette2-orientai-eco-gestion-lot1` (priorité haute). **En stand-by** sur décision de Matteo
(Telegram 13435, relayée par Jarvis : « go a) puis on stop ici et on met en stand by, on reprendra ce week-end »).
Le détail mesuré est dans `RAPPORT-lot1.md` (point d'étape d'avant les bancs) et
`results/demo/2026-10-22-eco-eclaireur/RAPPORT.md` (éclaireur, diagnostic, budget). Cette note dit où on en est et
quoi faire, dans l'ordre.

## 1. Où

- Worktree `~/projets/OrientIA-wt-eco`, branche `feat/eco-gestion-lot1`, poussée ; tête = le commit de cette note.
- PR brouillon **#282** vers `main` (CI seulement) : **ne pas merger**, rien en prod. Dépôt vérifié PRIVÉ.
- Version : **v2n**. Empreintes (`src/api/v2.py` `ATTENDU_V2N`, `docs/prod/empreintes_attendues.json`) : `src_v2_sha`
  **73ce94059c41**, prompt v8 **6cc3df7891b4 gelé** (`VALIDES`), base **2e84c02478c2** (canonique **3bf1c42f6f27**,
  `data/processed/` du worktree), corpus d23a444806cd ; corpus B2 d'entrée de la base 359a3ba7318b.
- Suite complète du 22/10 au soir, sur ce code : **4 919 verts, 0 rouge**, 57 ignorés. Test d'accès rejoué : 112 vert,
  1 accepté, 5 pré-existants, 0 rouge (tableau identique à l'octet à `mesures/ACCES-lot1.md`).

## 2. Fait le 22/10 après le clear (commits de la branche)

| Commit | Objet |
|---|---|
| `f6d53df5` | R1 retirée des BUT (Matteo, terminal) : 37 lignes (TC 33, GACO 4) par script (`retirer_r1_but.py`) |
| `533fd59a` | base reconstruite 2e84c02478c2 ; diff : exactement 37 liens `rejete` -> `valide`, rien d'autre ; prompt v8 gelé |
| `de9d1ccb` | lanceur des éclaireurs ouvert à la v2n (argparse refusait `v2n`) |
| `0480d340` | suite complète verte : sigles tirés de la base régénérés (B138, 76 sigles éco), leviers C4 et derive, 11 recomptes |
| `83134854` | éclaireur v2n, 13 tours, 2,027162 USD (plafond 2,00 dépassé de 0,027162, erreur de marge de ma part) |
| `39d1b427` | garde `coupe_avant_tour` + marge 0,43 + témoin ; diagnostic K8 et E11 (antérieurs, B139, B140) ; budget réestimé |
| (cette note) | suite E14 à E16 (13435), 0,288422 USD ; stand-by |

Règle durable de Matteo (22/10, tapée dans ce terminal) : **une décision qu'il prend sur Telegram et que Jarvis relaie
avec le numéro de son message vaut sa validation.** Sans numéro, le demander.

## 3. Éclaireur : terminé, 16 tours, 2,315584 USD

K1, K2, K3, K5, K6, K7, K9 verts ; K4 vert au critère avec deux défauts (LAS présentée comme la licence de droit, B140 ;
portail AES compté en double droit-éco) ; **K8 rouge** (élargissement arrêté au département ; cause antérieure, B139) ;
K10 rouge au premier passage, vert à la suite. Le lot a dépensé **2,315584 USD sur 10**.

## 4. Décisions ouvertes (Matteo, par Jarvis)

1. **Budget du banc de recette (b).** Aucun plan v2n écrit. Repère : recette v2l (143 tours : vertical 79 jugé à
   l'aveugle, lot_v2 64). Chez Scaleway (sans cache, 1,44 fois le plein Mistral) : plan v2l + 16 questions éco, 159
   tours, **environ 19,1 USD** [E] (section 5.4 du rapport de l'éclaireur). Disponible dans le lot : 10 - 2,32 = 7,68.
   - **Option 1, banc réduit, environ 6 USD** (5,8 + 0,43 de réserve) : 16 questions éco + lot_v2 ; retire le banc
     vertical entier (informatique 30, santé 29, maths 20) et la comparaison jugée contre v2i et ChatGPT.
   - **Option 2, banc complet, environ 19,5 USD** avec la réserve, budget du lot porté à **22 USD**. **Reco de Jarvis :
     option 2.**
   - Dans les deux cas : les questions éco n'ont pas de cartes S pour le juge (jugées par leurs critères K, ou cartes à
     écrire avant).
2. À faire accepter, inchangé depuis le point d'étape : psup:47244 (double Informatique / Droit voit les métiers de la
   licence Droit, reco accepter) ; les 5 cas pré-existants du test d'accès (DSCG, expert-comptable, avocat, PCSI deux
   fois ; B130, B134, B135).
3. **Section 6 de la relecture (insertion des masters éco) non validée** : 1 111 rattachements InserSup en `propose`,
   cachés à l'élève (raison « en cours de relecture », vérifié : 0 rendu). Jarvis la montre à Matteo après son oral.
4. B137 (référence de dérive) : arbitrage de Matteo, présenté par Jarvis avec le résultat du lot.

## 5. Chantiers à part (hors du lot, chacun avec sa mesure dans `docs/couverture/BACKLOG.md`)

- **B139** : recherche géographique vide sans « plus proches » au-delà du rayon (K8, pré-existant).
- **B140** : une LAS listée comme « licence » sans marque de type (E11, pré-existant).
- **B141** : défauts de forme de l'éclaireur (E8 « pardon », « dernière colonne » ; E9 « mène vers »), pas de retouche
  du prompt à la main.
- Aussi ouverts : B136 (rapprochement « astronaute »), B137 (référence de dérive : 312 des 2 392 taux d'emploi
  couverts), B142 (une mention de master comptée deux fois par sa graphie).

## 6. Ordre de reprise

1. `check_messages`, lire cette note, puis la section 5 et 6 de `results/demo/2026-10-22-eco-eclaireur/RAPPORT.md`.
2. Mesurer C: (seuils : construction ou suite complète au-dessus de 15 Go ; rejeu ciblé au-dessus de 14 ; sous 14,
   stop, push, prévenir Jarvis).
3. Attendre la décision (b). Puis écrire le plan et la règle de décision du banc de recette (`REGLE.md`, sur le modèle de
   `results/multiversion/2026-10-13_recette_v2l/REGLE.md`), réserve de garde au maximum mesuré (0,344148 pour une
   question éco ; 0,268 pour une conversation du banc v2l, B92), et le soumettre avant tout appel.
4. Banc de recette sur go, puis empreintes finales et `order-done` à Jarvis. Rien en prod sans procédure et go séparé.

## 7. Pièges

- **Disque C:** : 16,75 Go au dernier relevé (22/10, 18h44). Mesure : `powershell.exe -NoProfile -Command
  '[math]::Round((Get-PSDrive C).Free/1GB,2)'` (une fois, l'interop WSL a répondu par une erreur vsock : relancer). Une
  seule construction de base à la fois (5,9 Go de RAM).
- **pytest** : toujours `--basetemp=<scratchpad>/pytest_tmp`. Une suite complète y laisse environ 6 à 7 Go jusqu'à la
  passe suivante (24,6 -> 17,5 Go mesurés) ; la passe suivante le vide d'abord.
- **`rm -rf` refusé** par une règle de Matteo : ne pas contourner ; le ménage passe par Jarvis.
- **Railway** : la session de la machine avait expiré (22/10) ; Jarvis l'a renouvelée (`railway login --browserless`,
  lien envoyé à Matteo). Ne pas lancer de login soi-même. Le dossier n'est pas relié (`railway status`) : les commandes
  passent `-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api`.
- **Cerveau chez Scaleway** en prod depuis le 20/10, hérité par `railway run` : sans remise de cache, 0,156 USD par tour
  en moyenne sur les questions éco ; toute estimation faite sur Mistral est à refaire.
- **Garde des lanceurs** : elle teste total + marge avant chaque tour ; une marge sous le coût réel d'un tour laisse
  dépasser le plafond (vu le 22/10). Marge au maximum mesuré sur des tours de même forme.
- CSV de référence séparés par « ; » : un motif qui en contient un décale les colonnes sans erreur.
- Reconstruire C : passer le corpus en `--corpus` explicite et vérifier `entrees.corpus` du manifeste.
- Tables tirées de la base dans `src/v2` (`sigles_base.json`, `enrichissement_recherche.json`...) : les régénérer avec
  la base (B138), puis relever `src_v2_sha`.

## 8. Scratchpads

- Session du 22/10 au soir : `/tmp/claude-1000/-home-matteo-linux-projets/740352dc-49be-43df-833f-8db40141f892/scratchpad/`
  (`build_r1but/c/` base 2e84c02478c2 et son manifeste, copie de référence ; `ab_b2fd97/` et `main_src/` copies de code
  jetables ; `pytest_tmp/` environ 6 Go, jetable ; sondes `sonde_*.py`, `verif_diff.py`, `src_v2_sha.py`).
- Session d'avant le clear : `/tmp/claude-1000/-home-matteo-linux-projets/a5678d62-fe3a-4958-829e-4a6646bb1240/scratchpad/eco/`
  (`construire.sh` ; `build_lot1/c2/` base b2fd97f30598, référence du diff R1 BUT ; `acces_avant_main.json`, sortie
  « avant » du test d'accès).
- Rien d'indispensable n'y vit seul : la base du lot est dans `data/processed/` du worktree, les mesures retenues sont
  commitées.
