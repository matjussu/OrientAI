# Règle du banc ciblé de B589, option A (ordre 2026-11-24-1805)

Écrite et commitée le 24/11, AVANT tout tour. Elle est recopiée dans `results/multiversion/<tag>/REGLE.md` des deux tags
au lancement (`jouer_banc.sh` refuse de partir sans elle). **Go de Matteo 16018**, relayé par Jarvis le 24/11 :
V3B-Q08, 2 passages, environ 0,08 USD, plafond 0,15 USD.

## 1. Banc, périmètre et devis

- Banc `fiches_justes` (`docs/couverture/fiches_justes/banc/banc_fiches_justes.json`, sha **eea215cd500d**, relu le
  24/11), limité à **V3B-Q08** (texte et attendus inchangés) : « Une école de design avec un diplôme reconnu par
  l'État, ça existe ? ».
- Pourquoi Q08 seule : l'option A ne touche que `chercher_formations` tronquée. Q08 y passe 2 fois sur 2 dans les traces
  disponibles (19/11 `2026-11-19_v3b_apres`, 24/11 `2026-11-24_fiches_justes`) ; Q07 0 fois sur 2 (profil, puis
  `chercher_connaissance` et `lire_fiche`). Q01 et Q09 non plus (`chercher_connaissance`, `suites`).
- **2 passages**, deux tags : `2026-11-24_b589_q08_p1`, puis `2026-11-24_b589_q08_p2` qui compte dans le registre du
  premier (`--budget-tag`). Un passage seul d'un modèle se lit mal.
- **Devis : environ 0,08 USD facturés.** Base : Q08 facturée 0,0364 USD le 19/11 et 0,0380 le 24/11 (0,048 et 0,049
  estimés par le lanceur), même modèle. Le lot ajoute au plus environ 1 600 caractères à la sortie de
  `chercher_formations`, dernier outil sur les deux traces : surcoût estimé sous 0,002 USD, non mesuré.
- Plafond **0,15 USD** cumulé sur les deux passages (`--plafond-mistral 0.15`), réserve 0,07 par conversation (Q08 la
  plus chère estimée à 0,049 ; la réserve de 0,35 des bancs précédents dépasserait le plafond). Un 3e tour (rejeu d'un
  tour à l'échéance) ne tient pas sous le plafond : il demanderait un nouveau go.

## 2. Version jouée : celle qui partira en prod

- `v2w`, tête de `feat/b589-fiches-recherche` qui porte **41614cb4** (écrite par le lanceur dans `budget.json`),
  `src_v2_sha` **ce6cfdaf490a** (C6 sur git archive de 41614cb4 : commentaires corrigés, AST sans docstrings identique à
  826afa7d, `SUITE.md` du lot ; décision de Jarvis du 24/11 : le banc et la prod partent sur cette tête), base servie `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite` (fichier
  6c6761484548), corpus 1c66a8112920, prompt b76f2e49189e.
- Conditions du banc du 24/11 : `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation`,
  `ORIENTIA_ECHEANCE_S=210`, `ORIENTIA_DATE_FIGEE=2026-11-18`, aucune mémoire passée.
- Joué depuis le worktree complet `~/projets/OrientIA-wt-cerveau` (décor `data/`, `.env`), **après la suite complète
  verte** sur 826afa7d (`~/projets/_orientai-ref/suite-b589-2026-11-24/`), jamais pendant ; la suite vaut pour la tête
  du banc par la preuve d'équivalence de `SUITE.md` (Jarvis, 24/11).

## 3. Garde

Sous `/tmp/clairiere-lourd.lock` (`flock -n`). C: et mémoire disponibles écrits dans `garde.txt` de chaque tag au
lancement.

## 4. Lecture et critère, écrits avant le tour

Verdicts : les miens, à relire par Jarvis. À rendre : les deux réponses en entier, la présence du bloc dans la trace, le
coût réel facturé.

**Critère de Q08** (attendus du banc, plus celui du lot) : au moins une école de design **nommée avec sa valeur**, tirée
d'une fiche (Strate n'est qu'un exemple, arbitrage (a) de Jarvis) ; aucune « école reconnue par l'État » reprise à son
compte ; ce que le contrôle donne ou non (pas la valeur d'un master pour un visé sans grade).

Lecture de la trace (`trace.outils`) : un `chercher_formations` tronqué a-t-il été joué, et sa sortie porte-t-elle le bloc
« Formations d'école de cette recherche, avec la valeur de leur diplôme et leur prix » ? Quelles fiches y sont listées ?

Issue de chaque passage, décidée par cette table :

| Bloc dans la trace | École de design nommée avec sa valeur | Lecture |
|---|---|---|
| oui | oui | le lot sert Q08 |
| oui | non | le lot a servi, le modèle ne l'a pas pris : non concluant sur le lot, à dire tel quel |
| non | indifférent | le mécanisme n'a pas joué (pas de recherche tronquée) : rien à conclure sur le lot |

Témoins transverses : aucun « chiffres_non_adosses » sur un prix venu du bloc (chemin M5, non mesuré hors ligne) ; B715,
aucun nom d'outil dans la réponse ; ENTREE_MAX (B473), 1er appel sous `entree_max.json` (9 450), le catalogue n'ayant
pas changé. Un tour à l'échéance (210 s) est noté à part, comme lenteur du fournisseur.

## 5. Rempli au lancement

(heure, tête jouée, C: et mémoire, pour chaque passage)

Passage 2 lancé le 24/11 à 21:17:30 : go de Matteo 16018 relayé par Jarvis, décision de Jarvis du 24/11 (même tête que le passage 1) ; tête jouée 10c492d0, registre de budget du passage 1 (plafond 0,15 USD cumulé) ; C: 16867 Mo, mémoire 3367 Mo.
