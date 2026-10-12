# Banc de recette v2i : règle de décision, écrite et commitée AVANT le premier appel payant

Ordre 2026-10-12-1748 (Jarvis), go de Matteo 12174 : lecture officielle de la couverture « lots, national », go du banc,
juge Opus 5.5 effort low. Chiffrage validé : `~/projets/_orientai-ref/couverture-2026-10-12/RECETTE-chiffrage.md`.
Décision de Jarvis sur les cartes du juge (12/10, 15:59Z) : lecture S pour décider, lecture A en complément (points 1 à 5
de son message, repris en S, P2, P9, V-SAN-18 et P8 ci-dessous). Aucun seuil ni aucune lecture ne change après le run.

## 1. Ce qui est joué

- **Version** : `v2i` du lanceur (`src/eval/multiversion/versions/v2i.py`, PR #261, branche `feat/multiversion-v2i`),
  construite par `src.api.v2.demarrer()` : refus de démarrer si une empreinte diffère d'`ATTENDU` de main b7e623a8
  (`src_v2_sha` 3a3fc50237e5, prompt v6 733f41e451a5, base 9b47dad5f5e5, corpus fd3d2ac321f1). Modèle zai-glm-5-3,
  filtre mistral-small-2603, point d'accès UE, échéance 120 s, un fil.
- **Banc** : vertical, `battery_verticale.json` sha f467374be3d7, 57 conversations, 79 tours, un passage.
- **Commande** (worktree `~/projets/OrientIA-wt-recette`, base copiée dans `data/processed/`, sha256 vérifié) :
  ```
  railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \
    env ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2i \
    ~/projets/OrientIA/.venv/bin/python -m src.eval.multiversion run --version v2i --banc vertical \
    --tag 2026-10-12_recette_v2i --plafond-mistral 6.00 --reserve-mistral 0.26
  ```
- **Budget** : plafond dur Mistral 6,00 USD facturés (`comptage.cout_facture`, cache compté), garde par conversation
  avec une réserve d'au moins 0,26 USD. Le coût est recompté depuis les `cout_facture_usd` des tours.

## 2. Juge (une passe, J2 + lecture A, mélangée à l'aveugle)

Dossier `judge_v2` du tag, graine `recette-v2i-2026-10-12`, consigne de nommage, lots de 6, agent `juge-aveugle`,
`claude -p` par stdin, Opus 5.5 (`claude-opus-5-5`) effort low, abonnement (refus si `ANTHROPIC_API_KEY` présente).
Fichiers jugés, gelés avant la préparation (`GEL_JUGE.json`, sha256 avant et après le juge) :

| Fichier du tag | Réponses | Cartes | Tâches |
|---|---|---|---|
| `v2i__vertical.jsonl` | générées par ce banc | **S** : figées du 26/09 | 79 (moins les tours en erreur) |
| `v2c__vertical.jsonl` | copie du lot C, sha 4fa9b43c9b64 | S | 79 |
| `chatgpt_web__vertical.jsonl` | copie de la référence du 25/09, sha 587965995606 | S | 34 |
| `v2iA__vertical.jsonl` | copie de `v2i__vertical.jsonl` | **A** : rendues aujourd'hui (base 9b47, corpus b2 034c48360afb) | 79 |

Cartes S : `cartes_lotC_2026-09-26.json` (sha c7618eec1262, 56 conversations), extraites des lots du 26/09 par
`extraire_cartes_lotC.py`. Témoin (`temoin_cartes_figees.txt`) : ces cartes reconstruisent à l'octet les 79 prompts
lus le 26/09 ; avec les cartes du jour, 74 sur 79 diffèrent. ChatGPT avait été jugé le 25/09 sur les cartes de ce
jour-là : dans cette passe il l'est sur celles du 26/09 (repère seulement, P5).

**V-SAN-18** : `exposition.json` ne lui expose aucune fiche ; le 26/09 elle a été jugée **sans carte** (1 verdict,
sans erreur, `2026-09-26_v2c/judge_v2/verdicts.jsonl`). Le point 4 de Jarvis l'excluait « après avoir vérifié qu'elle
n'a pas été jugée le 26/09 » : elle l'a été, donc elle **reste** dans S et dans G1/G2, jugée sans carte comme le 26/09
(point signalé à Jarvis avant le run).

## 3. Seuils de décision (lecture S, v2i)

Calculs des rapports du 26/09, importés tels quels (`docs/cerveau/etape4/mesures/rapport_juge.py`, `recouvrement`,
`bloc` ; `docs/cerveau/lotC/mesures/rapport_juge_lotC.py`, `bloc_prudent`) :
- **G1** erreurs de fait sur les 59 tours hors recouvrement (avec le gate F), lecture (a), prudente : un tour en erreur
  technique ou en secours vide compte comme un échec, jugé ou non. **Au plus 5/59** (26/09 : 5/59).
- **G2** note moyenne (4 critères) sur les tours jugés des 79. **Au moins 3,93** (26/09 : 3,93).

**Verdict** :
- « gelable » : G1 et G2 tenus, et pas de dérive du juge (P1) ;
- « à la limite » : P7 ;
- « non concluant » : dérive P1 ; les deux lectures sont publiées, Matteo tranche ;
- « non gelable » : sinon.

## 4. Lectures en plus, chacune publiée avec sa mesure

- **P1, dérive du juge** : le lot C rejugé en S, comparé à ses chiffres du 26/09 (G1 5/59, note 3,93). Si l'écart
  dépasse 2 échecs ou 0,20 de note, il y a dérive. On publie alors G1/G2 de la v2i contre les seuils figés ET contre le
  lot C de la même passe, et le verdict est « non concluant ».
- **P2, erreurs de fait relues, règle de classement écrite avant le run** : chaque erreur de fait de la v2i en S est
  relue à la main contre la base 9b47. Elle est classée « **carte périmée** » si les trois conditions tiennent :
  (i) le motif du juge oppose la réponse à un chiffre ou un fait de la carte du 26/09 ;
  (ii) ce chiffre ou ce fait a changé entre la carte du 26/09 et la base 9b47 (même fiche, même champ) ;
  (iii) la réponse donne la valeur de 9b47 (même unité, à l'arrondi affiché près).
  Sinon elle reste une erreur. Une « carte périmée » sort de G1 ; le décompte est publié avec et sans elle, tour par
  tour (tour, phrase, valeur de la carte, valeur de 9b47, verdict A du même tour).
- **P3, secours** : leur nombre est publié (26/09 : 6 au vertical, dont 1 vide). Un secours vide compte comme échec
  dans G1. Plus de 6 secours donne un constat écrit.
- **P4, refus** : publiés à côté du lot C (8 le 26/09). Un refus sur une conversation de P8 est compté à part.
- **P5, échantillon de 34 tours** : erreurs et note de la v2i, publiées à côté de ChatGPT + recherche (0/34 et 4,67 le
  25/09, et son rejugement dans cette passe). Repère, pas un seuil.
- **P6, arrêts** : plafond atteint, plus de 10 % de tours en erreur technique (plus de 7 sur 79), empreinte différente
  d'`ATTENDU`, juge coupé. Dans chaque cas : arrêt immédiat, ping Jarvis, aucune relance sans go.
- **P7, à la limite** : G1 à 6/59, ou G2 dans [3,88 ; 3,93[. Matteo choisit entre une 2e passe (sur go) et des
  correctifs.
- **P8 (Jarvis)** : G1/G2 publiés sur les 79 tours ET sans les 8 conversations dont la fiche est absente de la base
  ou hors des trois domaines. Liste figée : **V-INF-02, V-INF-04, V-INF-05, V-INF-08, V-MAT-08, V-SAN-05, V-SAN-15,
  V-SAN-16** (13 tours, tous hors recouvrement ; reste 66 tours, dont 46 hors recouvrement). La décision se prend
  sur les 79. P8 s'applique aux lectures S et A.
- **P9 (Jarvis), lecture A** : G1/G2 de la v2i sur les cartes du jour, publiés comme complément, pas de décision. Pour
  chaque « carte périmée » de P2, le verdict A du même tour est publié ; un désaccord (P2 dit « carte périmée », A dit
  « erreur ») est listé.

## 5. Ordre

1. Génération : 79 tours. Point vers Jarvis (coût facturé, erreurs techniques, secours) avant toute préparation du juge.
2. Sur son feu vert : gel, copie des fichiers figés, préparation (`juger preparer --dossier judge_v2 --graine
   recette-v2i-2026-10-12 --consigne-nommage --cartes-figees cartes_lotC_2026-09-26.json --cartes-du-jour v2iA`),
   passe du juge, collecte.
3. Rapport rejouable depuis `judge_v2/verdicts.jsonl` (script dans ce dossier) ; BACKLOG en PR docs.
