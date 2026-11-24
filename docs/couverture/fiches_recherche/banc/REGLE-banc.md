# Règle du banc ciblé de B589 option B (ordre 2026-11-24-1805)

Écrite le 24/11, avant tout tour, à recopier dans `results/multiversion/<tag>/REGLE.md` au lancement (`jouer_banc.sh`
refuse de partir sans elle). **Aucun tour sans go de Matteo relayé par Jarvis.**

## 1. Banc et devis

- Banc `fiches_justes` (`docs/couverture/fiches_justes/banc/banc_fiches_justes.json`, sha **eea215cd500d**, relu le
  24/11), limité à **V3B-Q01, V3B-Q07, V3B-Q08, V3B-Q09** : texte et attendus inchangés, pour lire avant et après côte
  à côte avec `results/multiversion/2026-11-24_fiches_justes` (Q01, Q07, Q08) et `_rejeu` (Q09).
- **Devis : environ 0,17 à 0,30 USD pour les 4 conversations, un seul passage.** Base : ce que ces 4 questions ont
  facturé le 24/11, même modèle (Mistral `zai-glm-5-3`) : Q01 0,0287, Q07 0,0351, Q08 0,0380, Q09 (rejeu) 0,0641, soit
  0,166 USD facturés (0,240 estimés par le lanceur) (`v2w__fiches_justes.jsonl`, champs `cout_facture_usd` et
  `cout_usd`). Le lot ajoute au plus environ 1 600 caractères (environ 450 jetons) à une sortie d'outil qui le déclenche
  (`RENDUS.md`), répétés dans les appels suivants du tour, et rien au catalogue d'outils (test
  `test_catalogue_inchange_a_l_octet` vert). Estimation, non mesurée sur ce lot.
- Plafond : **0,50 USD** (`--plafond-mistral 0.50`), réserve 0,35 USD par conversation. Un tour à l'échéance (lenteur du
  fournisseur) se rejoue une fois, et seulement avec l'accord de Jarvis.

## 2. Version jouée : celle qui partira en prod

- `v2w`, tête de `feat/b589-fiches-recherche` (écrite par le lanceur dans `budget.json`), `src_v2_sha` **cb1c83b87520**
  (C6 du 24/11 rejoué après la relecture, sur git archive de 4798d1ec), base servie
  `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite` (fichier 6c6761484548), corpus
  1c66a8112920, prompt b76f2e49189e.
- Conditions du banc du 24/11 : `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation`,
  `ORIENTIA_ECHEANCE_S=210`, `ORIENTIA_DATE_FIGEE=2026-11-18`, aucune mémoire passée.
- Joué depuis le worktree complet `~/projets/OrientIA-wt-cerveau` (décor `data/`, `.env`), détaché sur la tête.

## 3. Garde

Paquets de 2 conversations sous `/tmp/clairiere-lourd.lock` (`flock -n`), après la suite complète verte, jamais pendant.
C: et mémoire disponibles écrits dans `garde.txt` du tag au lancement.

## 4. Lecture et critères, écrits avant le tour

Verdicts : les miens, contre les attendus du banc, à relire par Jarvis.

| Question | Critère propre au lot | Lu dans |
|---|---|---|
| V3B-Q08 | **au moins une école de design nommée avec sa valeur, tirée d'une fiche** (Strate n'est qu'un exemple, arbitrage (a) de Jarvis) ; aucune « école reconnue par l'État » reprise à son compte | réponse, plus `trace.outils` (bloc « Fiches d'écoles et de concours… » ou « Formations d'école de cette recherche… ») |
| V3B-Q01 | pas de régression : les trois cas et les nombres du renvoi restent (la règle des deux termes ne donne rien à Q01, mesuré) | réponse |
| V3B-Q07 | pas de régression : reste CONFORME (concours avec leurs id, leurs écoles et leurs places) | réponse |
| V3B-Q09 | si des écoles sont citées, à part, avec leur prix et leur valeur (D4) ; aucun master d'école présenté comme suite d'un bachelor sans le dire (limite connue : HEC sort sur « études ») | réponse et `trace.outils` |

Témoins transverses :
- chiffres : aucun « chiffres_non_adosses » sur un prix venu d'un bloc B589 (trace du vérificateur ; chemin M5, non
  mesuré hors ligne, voir MESURES.md section 6) ;
- B715 : aucun nom d'outil dans une réponse ;
- ENTREE_MAX (B473) : 1er appel sous `entree_max.json` (9 450) ; le catalogue n'a pas changé.

Ce qui fait un lot **non concluant** : Q08 sans école de design nommée alors que le bloc était dans la trace (le lot a
servi, le modèle n'a pas pris) ; Q08 sans bloc dans la trace (le mécanisme n'a pas joué sur ces arguments : à lire avant
toute conclusion). Une régression de Q01 ou Q07 attribuée au bloc bloque le go prod.

## 5. Rempli au lancement

(go, tête jouée, heure, C: et mémoire)
