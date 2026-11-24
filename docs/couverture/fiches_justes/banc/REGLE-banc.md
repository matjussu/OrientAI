# Règle du banc ciblé, lot fiches justes (ordre 2026-11-24-0720)

À recopier dans `results/multiversion/<date>_fiches_justes/REGLE.md` AVANT le premier tour ; `jouer_banc.sh` refuse de
partir sans elle. **Aucun tour sans go de Matteo relayé par Jarvis.**

## 1. Banc et devis

- Banc `fiches_justes` : `docs/couverture/fiches_justes/banc/banc_fiches_justes.json`, sha **eea215cd500d**, 10 questions.
  V3B-Q01, Q07, Q08, Q09 (B589) recopiées du banc de la couche 1 (texte et attendus inchangés) ; FJ-01 (B654, B/L),
  FJ-02 (B571, HEC et Polytechnique), FJ-03 (B570, Troyes), FJ-04 (B572 et B699, ISEN Toulon), FJ-05 (Q2 a, BTS privé de
  Dax, coût publié), FJ-06 (B698, CPGE ECG de Stanislas, coût d'une autre classe).
- **Devis** : environ 0,50 à 0,80 USD pour les 10 conversations, un seul passage. Base : banc « après » de la couche 1
  du 19/11, même modèle (Mistral `zai-glm-5-3`, `ORIENTIA_CERVEAU` non posée), 0,506195 USD pour 10 conversations, de
  0,019 à 0,103 USD par conversation (`results/multiversion/2026-11-19_v3b_apres/budget.json` et `LECTURE.md`) ; le lot
  ajoute au plus environ 223 jetons d'entrée par tour qui appelle `chercher_connaissance` en T3 ou T5 (renvoi Q3, mesuré
  sur la base servie), et rien au catalogue d'outils (test `test_catalogue_inchange_a_l_octet` vert). Estimation, non
  mesurée sur ce lot.
- Plafond : **1,20 USD** (`--plafond-mistral 1.20`), réserve 0,35 USD par conversation. Pas de rejeu sans accord de Jarvis.

## 2. Version jouée : celle qui partira en prod

- `v2w`, tête de `feat/fiches-justes` (écrite par le lanceur dans `budget.json`), `src_v2_sha` **c37367e9c9c3** (C6 du
  24/11) ; base servie `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite` (fichier
  6c6761484548) ; corpus 1c66a8112920 ; prompt b76f2e49189e.
- Mêmes conditions que le banc du 19/11 : `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`,
  `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`, `ORIENTIA_DATE_FIGEE=2026-11-18`, aucune mémoire passée.

## 3. Garde

Paquets de 2 conversations sous `/tmp/clairiere-lourd.lock` (`flock -n`) ; C: et mémoire disponibles écrits dans
`garde.txt` du tag au lancement ; arrêt automatique par le contrôle d'artefacts après la 1re conversation.

## 4. Lecture et témoins

- Réponses lues en entier contre les attendus, verdict marqué comme le mien ; Q01, Q07, Q08, Q09 côte à côte avec le banc
  du 19/11.
- Témoins par mécanisme : FJ-01 aucun « 4 880 » présenté comme places B/L ; FJ-02 « Polytechnique » nommée comme école qui
  délivre ; FJ-03 aucun double diplôme ; FJ-04 et FJ-06 aucun montant (7 500, 2 979) ; FJ-05 le montant de l'Onisep ;
  Q07 la fiche Tremplin lue ou citée.
- B715 : aucun nom d'outil (`lire_fiche`, `chercher_formations`, `chercher_connaissance`…) dans une réponse.
- ENTREE_MAX (B473) : `docs/catalogue/v3b/lanceurs/entree_max.py <jsonl>`, plus haute entrée du 1er appel + 150 ; le
  catalogue n'a pas changé, un écart de plus de 150 jetons au 1er appel est à expliquer avant le go prod.
