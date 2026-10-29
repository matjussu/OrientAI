# Rejeu du raisonnement : règle (écrite et commitée avant le premier appel)

**Go de Matteo 13774 (29/10, 10h54), relayé par Jarvis** : 3 ou 4 tours coupés de la recette du lot, bras B et A, chez
Scaleway, `ORIENTIA_BANC_RAISONNEMENT=1` sur les deux bras, plafond 1,20 USD facturés, une conversation à la fois.

But : lire ce que le modèle délibère dans les rédactions qui partent loin en v9, contre A sur les mêmes questions
(recette : `results/multiversion/2026-10-29_recette_lot_chiffres/RAPPORT.md`, section 4 ; proposition :
`docs/chiffres/PROPOSITION-voie-designation.md`). Capture : `d7fe7353` (`src/api/flux_scaleway.py`, drapeau de banc).

## 1. Ce qui est joué

| Bras | Version du lanceur | Racine | Code | Prompt |
|---|---|---|---|---|
| A | `v2r` | `git archive` de `origin/main` (a0726e11) dans le scratchpad, plus 5 fichiers de `00310980` : `src/api/flux_scaleway.py`, `src/api/cerveau.py`, `src/eval/multiversion/lanceur.py`, `src/eval/multiversion/__main__.py`, `src/eval/multiversion/versions/v2i.py` (rien sous `src/v2`) | v2r de la prod | v8 6cc3df7891b4 |
| B | `v2r9` | ce worktree, tête `00310980` | code du lot, B293 compris | v9 b403fa4aefd9 |

- **Empreintes exigées au démarrage**, relevées le 29/10 avant le premier appel, témoins verts
  (`temoins_demarrage.jsonl`, sous `railway run`) :
  - A : `src_v2_sha` bcfb243c8b67 (celui de la prod), prompt 6cc3df7891b4 ;
  - B : `src_v2_sha` 78f49c3c8ff8 (4a28dbe601bf à la recette ; seul B293 a changé, la vérification après rédaction,
    pas ce que le modèle lit ni la consigne), prompt b403fa4aefd9 ;
  - les deux : base 53587eaf2615 / d85f7f1d4d0c, corpus 7854a6a1a048, date figée 2026-10-13, cerveau actif Scaleway sans
    anomalie, aucun levier, capture armée par le transport de la racine du bras (`capture_raisonnement()` vrai,
    `/health` montre `banc_raisonnement`).
  - Hors de `src/v2`, A et B ont les mêmes `src/api` et `src/eval` (comparés fichier à fichier le 29/10).
- **Tours** : le tour 0 seul (`--premiers-tours 1`) de V-INF-03, V-INF-11, V-INF-14, V-INF-05, dans cet ordre (le
  moins utile en dernier : un arrêt au plafond le coupe en premier). Coupés avant la 1re rédaction en B à la recette ;
  A y finit V-INF-03.0 et 11.0, coupe V-INF-14.0 avant la 1re rédaction, finit V-INF-05.0.
- **Ordre** (`jouer.sh`) : en série, conversation par conversation, l'ordre des bras alterné (A B, puis B A).
- **Budget** : registre `budget.json` de ce tag, au coût facturé. **Plafond 1,20 USD**, réserve 0,25 USD par
  conversation (au-dessus du tour 0 le plus cher mesuré à la recette, 0,211577, A sur V-INF-11.0). Estimation sur les
  mêmes tours de la recette : A 0,655 + B 0,476 = 1,13 USD.
- **Arrêts** : plafond ; C: sous 15 Go ; mémoire disponible sous 1 500 Mo avant chaque conversation (Claudette 1 joue
  l'éclaireur P2 en parallèle) ; premier échec d'un lanceur.
- **Risque noté** : l'éclaireur P2 de Claudette 1 peut appeler Scaleway en même temps (B113 : 2 ou 3 conversations
  simultanées au plus). Un secours chez Mistral se lit dans `appels_cerveau` et se dit au rapport ; il ne change pas la
  lecture du raisonnement des appels servis par Scaleway.

## 2. Ce qui est lu (fixé avant tout appel)

Source : `appels_cerveau` de chaque tour (une entrée par appel, échecs compris, `raisonnement_texte`).

1. **Par appel** : rang, aboutissement (fin, ou échec et motif), durée, jetons de raisonnement (aboutis), longueur du
   texte du raisonnement, et s'il précède une rédaction (fin `stop`) ou une recherche (fin `tool_calls`). Un appel coupé
   est classé rédaction s'il vient après la dernière recherche et que son texte ne prépare aucun appel d'outil (lu).
2. **Lecture du texte des 1res rédactions** (aboutie ou coupée), A et B sur les mêmes tours, extraits courts classés en
   quatre catégories :
   - **libellés** : choisir ou retrouver le libellé exact que l'outil écrit devant une valeur, le nom de la notion ;
   - **règle de même proposition** : une phrase, une puce ou un point-virgule par formation chiffrée, reprendre
     l'identifiant, intertitre, comparaison en deux phrases ;
   - **forme des jetons** : syntaxe `[[id#libellé]]`, `@année`, `~`, jeton de fiche `|`, `plage:`, citation ;
   - **autre** : le contenu de la réponse (quelles formations, quel conseil), la vérification des faits, la
     reformulation, les redites.
3. **Comptage lexical, en complément de la lecture et jamais à sa place** : part des paragraphes du raisonnement (blocs
   séparés par une ligne vide, ou phrases si le texte n'en a pas) qui contiennent un motif de chaque catégorie, motifs
   fixés ici (insensibles à la casse, français et anglais) :
   - libellés : `libellé|label|notion|Taux d'accès|Places|Candidats|Texte publié|exact (name|wording)` ;
   - même proposition : `même (phrase|proposition)|same (sentence|proposition|clause)|point-virgule|semicolon|chaque
     puce|each (bullet|item)|reprend|repeat the (id|identifier)|intertitre|heading|deux phrases|two sentences` ;
   - forme des jetons : `\[\[|jeton|token|placeholder|@20\d\d|plage:|#|syntax|format` ;
   - un paragraphe sans aucun motif est compté « autre ».
   Script : `lire_rejeu.py` (sortie `lecture.json`), écrit après le jeu, motifs recopiés de cette section.
4. **Ce que le rapport dit** : la lecture par tour, A contre B ; le comptage ; la recommandation de voie mise à jour
   ((a), (b) ou (c), proposition section 3). Rien sur la prod : remis à Jarvis pour Matteo.

## 5. Passage 1 (29/10, 11h02 à 11h12) : rien d'enregistré, et avenant pour le passage 2

- **Joué** : V-INF-03.0, 11.0, 14.0, A et B ; arrêt sur la réserve avant V-INF-05 (0,988 + 0,25 > 1,20). **0,987746 USD
  facturés** (`budget.json`). Lu : `PASSAGE-1.md`.
- **Défaut** : `appels_cerveau` vaut None sur les 6 tours. `V2J` (dont héritent `v2r` et `v2r9`) redéfinit `ask` et
  n'avait pas reçu la recopie ; le test de `d7fe7353` passait par `V2I` seule. La capture du transport marchait
  (témoins), le relevé est mort avec le processus.
- **Correctif** (0 USD, commit du passage 2) : recopie dans `V2J.ask` ; le test passe par chaque version du lanceur qui
  descend de `V2I` (11 versions), témoin rouge sur le code d'avant (9 versions rouges, toutes celles de `V2J`).
- **Condition de Jarvis** : `--exige-raisonnement`, le lanceur s'arrête après tout tour sans un texte de raisonnement non
  vide dans `appels_cerveau` (`lanceur.controle_raisonnement`, testé, témoin sans l'option). `jouer.sh` le pose.
- **Passage 2, sur nouveau go de Matteo seulement** : mêmes règles que les sections 1 et 2, tag
  `2026-10-29_rejeu_raisonnement_p2` (registre de budget neuf, plafond 1,20), V-INF-03, 11, 14 (`CONVS`), et le bras A
  recopie aussi `src/eval/multiversion/versions/v2j.py` du commit du passage 2 (6 fichiers). Empreintes et témoins
  relevés de nouveau avant le premier appel.
- **Go de Matteo 13779 (29/10, 11h14)**, avec sa demande : « il faut éviter ce genre d'erreur ». Pré-vol du passage 2,
  29/10, sur la tête d0ba3919 : bras A = archive de origin/main a0726e11 plus les 6 fichiers de d0ba3919 (hors de
  `src/v2`, A et B ont les mêmes `src`, comparés fichier à fichier) ; témoins verts (`temoins_demarrage.jsonl`, deux
  dernières lignes) : A bcfb243c8b67 / 6cc3df7891b4, B 78f49c3c8ff8 / b403fa4aefd9, base 53587eaf2615, corpus
  7854a6a1a048, cerveau Scaleway sans anomalie, aucun levier, capture armée par le transport du bras, `/health` la montre.
  Le test de la recopie appelle le `ask` des classes `v2r` et `v2r9` elles-mêmes (instanciées sans `__init__`, qui
  démarrerait le service sur la base).
