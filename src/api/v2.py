"""Service du cerveau v2 derrière `POST /v2/answer/stream` (ordre 2026-09-28-1525, lot 2).

Contrat : `docs/prod/CONTRAT-interface-v2.md` (trames, erreurs, délais) et `docs/prod/CONTRAT-prod.md` (sections 3 et 7).
Ce module construit le `Pipeline` de `src/v2/` comme la version servie du lanceur (`src/eval/multiversion/versions/`)
et l'entoure de plomberie ; il ne modifie pas le cerveau. `src_v2_sha` servi est celui que `ATTENDU` exige.

Démarrage vérifié par empreinte (CONTRAT-prod, 3.2) : si le code v2, le prompt, la base C ou le corpus de procédures
diffère de ce qui a été mesuré, le v2 ne démarre pas (`V2_INDISPONIBLE`) et le v1 continue de servir.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posés en prod :
- `garde_reponse_vide` : une réponse vide part en `token` + `done` au lieu de `REPONSE_VIDE` ;
- `verrou_absent` : deux tours simultanés d'une même conversation passent tous les deux ;
- `empreinte_ignoree` : le démarrage accepte une base ou un code qui n'est pas celui mesuré ;
- `formations_apres_token` : la trame `formations` part après `token` (G5, CONTRAT-forme-lotB 3.1) ;
- `coupure_sans_releve` : un tour coupé par `ORIENTIA_TIMEOUT` journalise sans ses appels ni son usage (le trou d'avant
  l'ordre 2026-10-26-1100) ;
- `fin_apres_flux_non_journalisee` : un tour qui finit après la fin de son flux (coupure, client parti) n'écrit pas la
  ligne de sa fin.
- `texte_non_note` : le texte de la réponse part sans que l'avis le dise (décision 14329).
Contrat de reprise (docs/reprise/CONTRACT.md) : le tour vit dans le moteur, le flux n'en est qu'une fenêtre. Leviers :
- `lecteur_coupe_producteur` : un lecteur qui se ferme avant la fin arrête la production du tour ;
- `garde_infinie` : un tour fini n'est jamais purgé ;
- `avis_quitte` : interrupteur allumé, un tour fini sans lecteur part encore en `quitte` ;
- `reprise_sans_sujet` : la reprise ne contrôle plus le sujet du tour (`src/api/server.py`).
Leviers de la forme (blocs, liens, sources, règle) : `src/api/forme.py`. Garde de rendu (B174) :
`src/api/garde_rendu.py`.

Lot B « forme » (docs/forme/CONTRAT-forme-lotB.md v1.0, contrat d'interface v1.1) : trames `etape_fin` et
`formations`, `done.verification`, `sources` dédoublonnée et nommée ; version v2f (prompt v4).
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from src.api.garde_filtre import ArretFiltre, filtre_en_panne, resultat_aide_seule

logger = logging.getLogger("orientia.api.v2")

RACINE = Path(__file__).resolve().parents[2]
# Version servie par ce code : la v2i (contrat Métiers v0.6, ordre 2026-10-06-2027 ; bascule écrite dans la branche par
# l'ordre 2026-10-07-1423, point 11, décision de Jarvis du 07/10 sur B1). MERGER CE CODE, C'EST METTRE LA v0.6 EN PROD :
# il n'existe plus de merge « neutre ». Aucune autre version n'est servable par ce code :
# - `ORIENTIA_V2_VERSION=v2h` exige le code de la prod v2h (`1bcaad534375`, main 97413b24), que ce dépôt ne porte plus
#   (`src_v2_sha` est le sha256 de tout `src/v2`) : elle refuse de démarrer au lieu de servir sous ce nom le code
#   modifié depuis (B1, contre-vérification J du 07/10 : la v0.5 NON PRÊTE serait partie en prod sous le nom v2h) ;
# - `v2g` et `v2f` refusent de même. Le retour arrière vers la v2h est le revert du merge (image de 97413b24), plus
#   aucun repli par la seule variable. Toute autre valeur refuse de démarrer.
# Lot v2 « forme, routeur, repères » (ordre 2026-10-13-1305) : ce code sert la v2j, et elle seule. La v2i refuse de
# démarrer ici comme les précédentes (`src_v2_sha` de la prod v1.1-fiches, 43f463190956, n'est plus celui de ce code) ;
# son retour arrière est le revert du merge, plus la variable de base.
# v2k (décision de Matteo 12358) : la v2j corrigée après son banc (consigne du filtre resserrée, encart doux, pas de
# source sous un texte figé). Ce code sert la v2k, et elle seule : la v2j refuse de démarrer (`src_v2_sha` changé).
# v2l (Matteo 12368, décisions de Jarvis du 13/10) : la v2k après son banc (échec D1b) : consigne v7.1, période d'un
# montant lue dans sa proposition, note de date, absences (fiches non lues, absence d'une valeur). Ce code sert la v2l,
# et elle seule : la v2k refuse de démarrer (`src_v2_sha` et prompt changés).
# v2n (lot 1 éco-gestion, ordre 2026-10-22-1450 ; « v2m » est pris par le chantier en pause de la PR #274, décision de
# Jarvis du 22/10) : la v2l plus le domaine économie-gestion (base neuve), la phrase de périmètre calculée depuis la base
# (prompt v8, B119) et les voies de prépa éco (B118).
# v2o (lot vitesse, ordre 2026-10-26-1425, go de Matteo 13512) : la v2l plus la liste d'outils compactée (L2, B145) et le
# plafond de sortie par appel avec repli (L3, éteint depuis son banc du 26/10 : PLAFOND_ACTIF).
# v2p (ordre 2026-10-26-1800, option A de Matteo 13542-13543) : la v2n plus L2, L3 éteint, base reconstruite avec les
# décisions 13521. Ce code sert la v2p, et elle seule : la v2l, la v2n et la v2o refusent de démarrer (`src_v2_sha` changé) ;
# son retour arrière est le revert du merge, plus la variable de base.
# v2r (train P1 de la couverture totale, ordre 2026-10-27-1915) : la v2p qui sert la base L3 (BTS, masters, licences,
# BUT, CPGE littéraires ; docs/couverture/p1/) : périmètre et clés de domaine lus dans perimetre.json (B180, B215),
# sigles de BTS et de BUT (B194), rangements lus une fois (B195), chaîne scientifique réservée aux voies scientifiques
# (B212). Prompt v8 inchangé. Ce code sert la v2r, et elle seule : la v2p refuse de démarrer (`src_v2_sha` et base
# changés) ; son retour arrière est le revert du merge, plus la variable de base.
# v2s (train P2 de la couverture totale, ordre 2026-10-28-0840) : la v2r qui sert la base L4 (formations spécifiques,
# docs/couverture/l4/) : types du lot L4 filtrables (B221). Prompt v8 inchangé. Ce code sert la v2s, et elle seule : la
# v2r refuse de démarrer (`src_v2_sha` et base changés) ; son retour arrière est le revert du merge, plus la variable de base.
# v2t (lot Dauphine, ordre 2026-10-30-0840 et avenant F1, Matteo 13851) : la v2s qui sert la base du lot (130 fiches nées
# du site de l'Université Paris Dauphine - PSL, valeurs « selon l'université », poursuites du site ; docs/universites/
# dauphine/lot/), F1 (fiches univ: désignées, bloc « universite », panneau selon_universite, recherche) et prompt v10.
# Ce code sert la v2t, et elle seule : la v2s refuse de démarrer (`src_v2_sha`, prompt et base changés).
# v2v (ordre 2026-11-02-1515, décision de Matteo 14020 et 14022) : la v2t plus l'interrupteur du vérificateur
# (`src/api/mode_verificateur.py`, ORIENTIA_VERIFICATEUR = actif ou observation ; docs/verificateur/). Étiquette neuve
# (Jarvis, point d'étape du 02/11) : les bancs et les journaux comparent par version, deux codes ne portent pas le même
# nom. Base, prompt v10 et corpus de la v2t ; seul `src_v2_sha` change. Ce code sert la v2v, et elle seule : la v2t
# refuse de démarrer (`src_v2_sha`). Le mode, lui, ne change pas l'étiquette : /health et le journal le disent.
VERSIONS = ("v2f", "v2g", "v2h", "v2i", "v2j", "v2k", "v2l", "v2n", "v2o", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x")
VERSION = os.environ.get("ORIENTIA_V2_VERSION") or "v2x"
# Prompt de la v2i : v6 (le v5 corrigé sur trois lignes, Matteo 11746, ordre 2026-10-07-1423). v2j : v7 (Matteo 12313).
PROMPTS = {"v2i": "v6", "v2j": "v7", "v2k": "v7", "v2l": "v7.1", "v2n": "v8", "v2o": "v7.1", "v2p": "v8", "v2r": "v8", "v2s": "v8",
           "v2t": "v10", "v2v": "v10", "v2w": "v11", "v2x": "v12"}


def prompt_version() -> str:
    """Prompt de la version servie, lu à l'appel (comme `avec_fil`)."""
    return PROMPTS.get(VERSION, "v4")


PROMPT = prompt_version()

# Empreintes de la v2g (servie du 04/10 20h34 à la mise en prod des métiers ; branche feat/fil-maths-f1, base F1
# décidée a49826ee3c9f, mesurées le 04/10) : F2
# (filtre domaines, outil suites, contrôle C4), plus la portée de l'insertion des masters dans lire_fiche (contrat
# débouchés 11.5 point 4 ; seul le texte des 172 masters rattachés diffère de 7bf3d52df15b, mesuré en F3 et F3 bis :
# docs/debouches/fil_maths/mesures/portee_insertion.json), plus le libellé des effectifs sortants et poursuivants
# (Matteo 11372 ; seul le texte des 211 fiches qui portent les deux effectifs change :
# docs/debouches/fil_maths/mesures/effectifs_insertion.json). Mesuré par le re-jeu de QA
# (results/demo/2026-10-04-qa-rejeu/). Les changer, c'est servir autre chose que ce qui a été mesuré.
ATTENDU_V2G = {
    "src_v2_sha": "5433d6b5a824",
    "prompt_fichier_sha": "380505e5c9ff",
    "base_sha256": "a49826ee3c9f7fd65c8b0a89f81d6fe0572f530112fa04f979dad7317560835f",
    "corpus_sha": "fd3d2ac321f1",
}

# Empreintes de la v2f mesurée (lot B « forme », CONTRAT-forme-lotB v1.0, section 7), servie jusqu'à F4 : base
# 43bd6039c36d (domaines M2). Historique des bases avant elle : c84404ba22aa (socle), 338a2e7c6482 (bachelors),
# 2472b5f03105. Gardées pour que `ORIENTIA_V2_VERSION=v2f` refuse ce code plutôt que de le servir sous un faux nom.
ATTENDU_V2F = {
    "src_v2_sha": "54c2ee199c5c",
    "prompt_fichier_sha": "380505e5c9ff",
    "base_sha256": "43bd6039c36d9bda7ff7756da42f803ce7da08b6a4585d45a466bc0b8c3c2545",
    "corpus_sha": "fd3d2ac321f1",
}


# Empreintes de la v2i servie par ce code (contrat Métiers v0.6 ; correctif hors ligne de l'ordre 2026-10-07-1423) :
# prompt v6 (le v5 validé en 11645, trois lignes corrigées et validées en 11746). Couverture, lots 1 et 2 (ordre
# 2026-10-07-1611) : src_v2_sha 2c02078a5e79, relevé sur `git archive` de 40a1ada6 le 07/10 (avant 6feb16e2f28d, le
# code du rebanc : correctifs hors ligne C1 à C5 et message de suites, option B de Matteo 11791 ; avant 7f241fce98a1 :
# diplômes de santé dans l'outil metiers, messages « reliés » vrais) ; base relue fd46fb1a0ff4 (canonique 77ab04b31eb8,
# relecture de Matteo 11782 et 11784 recopiée), avant c44cb994d85e. B15 et lot 4 de la couverture (ordre
# 2026-10-08-0820) : src_v2_sha 87e8d08850af, relevé sur `git archive` de acef4a32 le 08/10 (correctif 2 du rebanc,
# Matteo 11831 ; avant de49651b2eaf, le code du rebanc ; avant 2c02078a5e79, le code en prod) ; base relue f33ec6d7e1e8 / fichier 0174aadc8313 (relectures 11812, 11821, 11824 recopiées), avant
# fd46fb1a0ff4. B16, B17 et correctif 1 de B23 (ordre 2026-10-08-1350) : src_v2_sha 8ee248988c25, relevé sur
# `git archive` de 329a12a1 le 08/10 (correctif de la règle du prédécesseur, Matteo 11887 ; avant 8be64ee78bf2, le
# code du rebanc ; avant 87e8d08850af, le code en prod) ; base 943d7a1d9d2d (canonique f6caa8588d94 ;
# relectures 11869 et 11874 recopiées), avant 0174aadc8313. Suite du rebanc (go 11894, même ordre) : src_v2_sha
# 1f2ad237465a, relevé sur `git archive` de b472c166 le 08/10 (B17 portée section, CS par leur nom dans metiers et dans
# la recherche, phrase « sont reliés » tirée de la base ; avant 8ee248988c25) ; même base. B26 et B30 (ordre
# 2026-10-08-1755, go 11929) : src_v2_sha 2d580ad92793, relevé sur `git archive` de 0e0d0ebf le 08/10 (type cs, CS
# voisins d'une recherche typée, CS nommé dans trouver_formation, nature et durée dans lire_fiche ; avant
# 1f2ad237465a, le code en prod) ; même base. Lot ménage des outils, T1 et T2 (ordre 2026-10-09-0820, go 11950) :
# src_v2_sha e4f5875e40f8, relevé sur `git archive` de 40aae973 le 09/10 (pré-filtre sans plafond, types qui suivent la
# base ; avant 2d580ad92793, le code en prod) ; même base. Suite du lot (T3, B34, M3, go 11956) : src_v2_sha
# 088cfd5ed5d8, relevé sur `git archive` de b3d9dfc2 le 09/10 (avant e4f5875e40f8) ; même base. Lot prépas (ordre
# 2026-10-09-1335, décisions de Matteo 11993, 11998, 12001) : src_v2_sha 7f8e64a4adcf, relevé sur `git archive` de
# e7ea8879 le 09/10 (chaîne d'une prépa, données à plat dans src/v2, B31 dans le code, B36 ; avant 088cfd5ed5d8, le code
# en prod) ; même base. Correctif de l'éclaireur (P6, ligne lire_fiche d'une CUPGE) : src_v2_sha edd5e5192553, relevé
# sur `git archive` de b700b135 le 09/10 (avant 7f8e64a4adcf, le code de l'éclaireur). `src_v2_sha` change à chaque
# modification de `src/v2` : il
# est relevé sur le code final du lot, comme pour chaque version (tests/api/test_v2_route.py).
# Lot PASS/LAS (ordre 2026-10-10-0815, go de Matteo 12041) : src_v2_sha a76e834fce8c, relevé sur `git archive` de
# 4e234cb2 le 10/10 (avant 39eec1ef1647 au point d'étape, maillon « pour qui » remis au conditionnel ; edd5e5192553 en
# prod) ; base NEUVE 3b0cd297de49, empreinte canonique 38c6f29d2d17
# (avant 943d7a1d9d2d / f6caa8588d94 : bloc « Accès santé », B31, C1, entrée en 2e année). À merger avec l'envoi de la
# base sur le volume et la variable ORIENTIA_BASE_C_PATH, jamais avant. Correctifs D-1 à D-3 de l'éclaireur et garde du
# lanceur : src_v2_sha d3d02d57d1fa, relevé sur `git archive` de 1eec2feb le 12/10 (avant a76e834fce8c, le code de
# l'éclaireur) ; base, prompt et corpus inchangés. Correctifs du rebanc (B47 dans le vérificateur, S6 places, F-HSAN-02
# définition L612-3, IV ; go de Matteo 12069) : src_v2_sha 1f5a81990e68, relevé sur `git archive` de 1c6af795 le 12/10
# (témoin : la même fonction redonne d3d02d57d1fa sur 8f2b3dd8, le code du rebanc).
# Lot insertion (ordre 2026-10-12-1120, go de Matteo 12106) : src_v2_sha 395490e8e6d1, relevé sur `git archive` de
# 8c133d20 le 12/10 (témoin : la même fonction redonne 1f5a81990e68 sur 6145f8bf, le code en prod) ; base NEUVE
# 77eb9bed44c5, empreinte canonique 68ab218c61f8, construite depuis l'arbre propre de 84659551 (avant 3b0cd297de49 /
# 38c6f29d2d17 : prédécesseurs des BTS de santé, jeu CFA, chiffre national InserSup). Le sha du fichier change d'une
# construction à l'autre, pas le canonique (deux constructions du 12/10 : 77eb9bed44c5 et f4717a92e9d0, même canonique) :
# c'est CE fichier qui part sur le volume. À merger avec l'envoi de la base et la variable ORIENTIA_BASE_C_PATH, jamais avant.
# Correctifs D-1 et D-4 de l'éclaireur (go de Matteo 12124) : base NEUVE 9b47dad5f5e5, empreinte canonique 5b35c7eeebe1,
# construite depuis l'arbre propre de 5fb78c6b (avant 77eb9bed44c5 / 68ab218c61f8 : cause mesurée du manque d'insertion
# de 27 masters, libellés des champs nationaux) ; src/v2 inchangé, src_v2_sha 395490e8e6d1.
# Lot rendu propre (ordre 2026-10-12-1535, go de Matteo 12154 ; docs/couverture/rendu/) : src_v2_sha 3a3fc50237e5
# (avant 395490e8e6d1 en prod, témoin : la même fonction le redonne sur `git archive origin/main` 3882b0fd) ; code seul
# (R1 à R4 du rendu), base, prompt et corpus inchangés, aucune variable.
# B72, enrichissement de la recherche par intitulé (ordre 2026-10-13-0836, go de Jarvis ; docs/couverture/b72/) :
# src_v2_sha 027528e40667, relevé sur `git archive` de a0f8bc2c le 13/10 (avant 3a3fc50237e5 en prod, témoin : la même
# fonction le redonne sur `git archive origin/main` 0b4bc436 ; da33297a7aef sur cb5f0957, avant la décision de licence) ;
# code et fichier dérivé dans src/v2, base, prompt et corpus inchangés, aucune variable. Licence des libellés Formacode :
# usage accepté par Matteo (12227), mots internes jamais affichés à l'élève ; go de prod 12224.
# Fiches non trouvées, B74 à B77 (ordre 2026-10-13-1117, go de Matteo 12275 ; docs/couverture/fiches_non_trouvees/) :
# src_v2_sha 43f463190956, relevé sur `git archive` de 9006c735 le 13/10 (avant 027528e40667 en prod, témoin : la même
# fonction le redonne sur `git archive` de main 62e3d0f6) ; code et table dérivée dans src/v2, base, prompt et corpus
# inchangés, aucune variable. Prod sur go de Matteo.
ATTENDU_V2I = {
    "src_v2_sha": "43f463190956",
    "prompt_fichier_sha": "733f41e451a5",
    "base_sha256": "9b47dad5f5e5bd40c4913815ab6b6557e92363eab0fa5bdf614df3a929da276f",
    "corpus_sha": "fd3d2ac321f1",
}
# (La v2i de la prod v1.1-fiches ; ce code ne la sert plus depuis le lot v2.)
# Empreintes de la v2j (lot v2, ordre 2026-10-13-1305) : prompt v7 validé par Matteo (12313), base NEUVE (salaires
# InserSup de la promo 2022, canonique 8b2cd7faadd4, data/embeddings/base_c_20261013_v2j/ : contre 9b47, uniquement
# des ajouts, docs/v2/mesures/diff_bases_9b47_v2j.txt), corpus d23a444806cd avec la fiche et les repères (index
# recalculé sur go de Matteo). `src_v2_sha` relevé le 13/10 sur le code du lot ; il change à chaque modification de
# `src/v2` et se relève sur le code final, avant le banc.
ATTENDU_V2J = {
    "src_v2_sha": "20043fb9764f",
    "prompt_fichier_sha": "2bd4e134727d",
    "base_sha256": "8f1827b322de3114d7b0c5b2d86911bebb7ad9aba95e9724d674ca54a7eb4950",
    "corpus_sha": "d23a444806cd",
}
# (La v2j générée et contrôlée au banc du 13/10, run 920d5e93 ; ce code ne la sert plus.)
# Empreintes de la v2k : celles de la v2j (prompt, base, corpus inchangés), code relevé sur le code final avant la
# régénération ciblée (REGLE.md §9).
ATTENDU_V2K = {**ATTENDU_V2J, "src_v2_sha": "d590950cd67d"}
# (La v2k jugée au banc du 13/10, d7092958 : échec sur D1b ; ce code ne la sert plus.)
# Empreintes de la v2l : base et corpus de la v2j ; prompt v7.1 (e1c46652af9e) ; code relevé sur le code final du lot
# (88db754d, 3bc80f7b, a7aca8e7, fb5e69f3), avant le banc.
ATTENDU_V2L = {**ATTENDU_V2K, "src_v2_sha": "d10e3f72768e", "prompt_fichier_sha": "e1c46652af9e"}
# (La v2l servie depuis le 13/10 à 22h40 ; ce code ne la sert plus.)
# Empreintes de la v2n (lot 1 éco-gestion) : corpus de la v2j ; prompt v8 (6cc3df7891b4, validé par Matteo le 22/10) ;
# base NEUVE relue (13393), R1 retirée des BUT (Matteo, 22/10), canonique 3bf1c42f6f27 ; code relevé le 22/10 après le
# gel du v8 et la régénération des sigles tirés de la base (73ce94059c41). Banc de recette du 26/10 : échec sur D1a.
ATTENDU_V2N = {**ATTENDU_V2L, "src_v2_sha": "73ce94059c41", "prompt_fichier_sha": "6cc3df7891b4",
               "base_sha256": "2e84c02478c29380326a39cb24204821f1b48154b7dc4e6331129704bee0d877"}
# Empreintes de la v2o (lot vitesse) : prompt, base et corpus de la v2l ; banc vertical du 26/10 joué sur 5da9d893b4fe
# (L3 allumé) : échec sur D8 ; L3 éteint ensuite (PLAFOND_ACTIF), code relevé de nouveau : 0e6125b541dd.
ATTENDU_V2O = {**ATTENDU_V2L, "src_v2_sha": "0e6125b541dd"}
# Empreintes de la v2p : prompt v8 et corpus de la v2n ; code relevé sur l'arbre fusionné a4a3974a ; base reconstruite
# le 26/10 avec les décisions 13521 (canonique 1fe4c7040102), diff contre 2e84c02478c2 : 1 829 liens et 1 111 insertions,
# rien d'autre (docs/domaines/eco_gestion/lot1/mesures/attendus_reconstruction_13521.json).
ATTENDU_V2P = {**ATTENDU_V2N, "src_v2_sha": "1fdc4860dbb1",
               "base_sha256": "2389eda134b9aac080a6b92d94db74934b0150017b2efe9469968c82bf6a215e"}
# Empreintes de la v2r : prompt v8 de la v2p ; corpus NEUF (fiche « Comment je fonctionne » relue en 13687 : domaines,
# compte, Scaleway ; index recalculé le 28/10, docs/couverture/p1/mesures/index_13687.json) ; base L3 de Claudette 1 (lot L3, ordre 2026-10-27-1345,
# canonique d85f7f1d4d0c, docs/couverture/l3/RAPPORT-L3.md : faits de P1 et de la v2p inchangés) ; code relevé sur le
# code final du lot (docs/couverture/p1/RAPPORT-P1.md).
ATTENDU_V2R = {**ATTENDU_V2P, "src_v2_sha": "bcfb243c8b67", "corpus_sha": "7854a6a1a048",
               "base_sha256": "53587eaf261573a97067fac14acd964d7d10761675f93ab47994908364c09e12"}
# Empreintes de la v2s (train P2, ordre 2026-10-28-0840) : prompt v8 de la v2r ; corpus a553acf4db99 (fiche « Comment je
# fonctionne » au compte de la base P2, B261 ; règles des chaînes B220, B277 ; index 2e64e7f8d79f) ; base P2 de Claudette 1
# (fichier a54f69f9a042, canonique 2384ae0c4182, 33 547 formations ; diffs : docs/couverture/p2/mesures/
# diff_p2_finale_b284.txt puis diff_p2_finale_b276.txt). Relevées le 29/10 par `docs/couverture/p2/relever_empreintes.py`
# lancé depuis `git archive` de 52884e20 (src_v2_sha identique sur l'arbre ; B278 compris).
ATTENDU_V2S = {**ATTENDU_V2R, "src_v2_sha": "6bc4f7b1fc4a", "corpus_sha": "a553acf4db99",
               "base_sha256": "a54f69f9a04255ada1d52e7eb24db21e6a60709e9b1fb64be5469192beea2d9d"}
# Empreintes de la v2t : À RELEVER au gel du back, sur un `git archive` (comme la v2s, 60ddaa7b). Tant qu'elles valent
# « a_relever », la v2t refuse de démarrer : aucune version non relevée n'est servie par accident. Le prompt v10
# (8c50fd5d2442) attend la validation de Matteo, relayée par Jarvis.
ATTENDU_V2T = {**ATTENDU_V2S, "src_v2_sha": "f9853139b994", "prompt_fichier_sha": "8c50fd5d2442", "corpus_sha": "feb4fb4806ed",
               "base_sha256": "2e86c1b311619db8da68b20e069a27663c4d3cdadb12bcc4e93e0bd3976300b8"}
# Empreintes de la v2v : celles de la v2t, sauf `src_v2_sha` (pipeline : mode du vérificateur), relevé sur `git archive`
# du commit de la PR (docs/verificateur/CONCEPTION-observation.md, section 5). B415 (texte servi validé par Matteo le
# 15/11, Telegram 15443) : le secours « fiches » écrit la ligne d'insertion à paire par `outils._chiffres_insertion` ;
# seul `src/v2/pipeline.py` change, e9f4e54923d4 devient 9cf685c8525a, relevé sur `git archive` du commit de la PR.
ATTENDU_V2V = {**ATTENDU_V2T, "src_v2_sha": "9cf685c8525a"}
# v2w (mémoire de l'élève, ordre 2026-11-14-1900, CONTRAT-memoire v1.4) : la v2v plus le profil de départ, la proposition
# et le oui écrit, `ma_liste`, le bloc de mémoire et la consigne v11 ; B415 compris depuis la fusion de main du 15/11.
# `src_v2_sha` relevé sur `git archive` de la tête de la PR (`docs/memoire/relever_v2w.py --arbre`) ; corpus du lot M4
# (fiche « Comment je fonctionne » v2, B404, et calendrier Parcoursup 2027 en source officielle, B405 : 0638f3ff19b4,
# index `page` recalculé le 14/11 pour 0,008764 USD, docs/memoire/mesures/index_m4.json).
# Vague 2 (poursuites Onisep dans lire_fiche, GO de Jarvis du 16/11, ordre 2026-11-16-1340) : src_v2_sha 9f1fa1bbf3d4
# (avant cfd4c9b6fc26 en prod) ; à merger avec le train 1, dans le même déploiement que la base, jamais avant.
# Vague métiers (ordre 2026-11-16-2350, branche feat/vague-metiers, relevé sur git archive de 3e5064ef) : src_v2_sha
# 6b0761a39a19 ; à merger avec le train 1 et sa base, jamais avant (la base VM fait lever KeyError à l'ancien moteur).
# Train 1 (feat/train-1, 17/11) : src_v2_sha relevé sur git archive du code assemblé ; base du train promue (geste
# T-DERIVE du 17/11, docs/catalogue/train1/DERIVE-reference-2026-11-17.md), canonique d0a98214c9a7, refaite après le
# banc pour la seule raison des chiffres de page publique des nouvelles (décision de Jarvis du 17/11 ; diff : 7 024
# raisons changées sur 878 fiches, tout le reste identique, docs/catalogue/train1/RAISON-nouvelles-2026-11-17.md) :
# fichier 989775fc3c26, canonique fcf7540265c2 ; puis corrections de la revue des 20 fiches (Matteo 15637) : définition
# des inscrits de licence pro dans la table champ (seule différence, avec l'empreinte de la table des champs dans meta),
# fichier ed20697b9429, canonique 03cf2b976d58 ; src_v2_sha e84dba987b03 relevé sur git archive de c52f6cd8 (ligne
# InserSup sans taux, accord). Puis tables tirées de la base recomptées (sigles, enrichissement, correspondance du lot 4,
# 17/11) : src_v2_sha 370fa0340033 relevé sur git archive de 64670258 ; base refaite pour la seule entrée
# references_metiers de meta, fichier 0cf2d76283bc, canonique inchangée 03cf2b976d58 ; lire_fiche identique sur 3 490
# fiches (une sur dix, témoin : 73 écarts avec le moteur de 66c237ac). Locale jusqu'au go de Matteo pour le train (volume
# et ORIENTIA_BASE_C_PATH avec le déploiement, jamais avant).
# Relecture de l'affichage de la prod (ordre 2026-11-17-2011, PR moteur) : src_v2_sha 4a6533353fc4 relevé sur git
# archive de 05444dfe (avant 370fa0340033, train 1) ; puis fba37b0ec1c3 avec les retouches R1 à R10 de la
# contre-relecture (relevé sur git archive de ba4f60bc, 18/11) ; puis 1764dbaf231a avec la retouche du contrôle ciblé
# (en-tête Licence/Master des métiers, type nommé avant la ville ; relevé sur git archive de 59acba7c, 18/11) ; base,
# prompt et corpus inchangés.
# Relecture de la prod, PR B (base, ordre 2026-11-17-2011) : src_v2_sha 22014a4edbe7 relevé sur git archive de 534c9f84
# (avant 1764dbaf231a) ; base de contrôle construite le 18/11 sur b6edb4a0 (catalogue, A, B1, B2, C ; instrument : A, B1,
# B2 du code d'avant retombent sur le train 1), fichier 614aab176ff7, canonique 45585a2ac032 (avant 0cf2d76283bc /
# 03cf2b976d58) ; prompt et corpus inchangés. Base et code ensemble (volume et ORIENTIA_BASE_C_PATH avec le déploiement).
# V3b couche 1, écoles privées reconnues (ordre 2026-11-16-1340), avec la PR B (#343) et la relecture d'affichage de
# Claudette 1 fusionnée le 19/11 (d75467e1). C6 du 19/11 (fin d'après-midi) sur la tête 7ff1057d : src_v2_sha d496e341b0b5 (git
# archive ; le rendu des fiches d'école est dans src/v2 depuis B585) ; base reconstruite au code 7ff1057d (prix d'un
# cursus d'un an publié tel quel, A4 ; construire.sh, contrôles, canonique, témoins verts), fichier 6c6761484548,
# canonique 32ea3ed05ef4 ; corpus 1c66a8112920 (fiche à 35 000 formations, Matteo 15782) ; prompt inchangé. Avant :
# c2429537c99c, 4e7f5b8c6378 / d0430277a98e (19/11 après-midi) ; bf5d8e0da77a / b3502dd143a9 (matin) ; 22014a4edbe7,
# 614aab176ff7 / 45585a2ac032 (PR B). Base et code ensemble (volume et ORIENTIA_BASE_C_PATH avec le déploiement), sur go
# de Matteo.
# Lot A après prépa (ordre 2026-11-21-1235), C6 du 21/11 : src_v2_sha 48e853905c25 relevé sur git archive de 5236f4c6 (retouches
# après le banc éclaireur ; avant 88c1654a0a71, puis d496e341b0b5 en prod) ; base, prompt et corpus inchangés. À merger seulement sur go de Matteo : merger,
# c'est mettre le lot en prod (code seul, docs/catalogue/apres-prepa/PROCEDURE-prod-lot-a.md).
# Fiches justes (ordre 2026-11-24-0720, PR #352), C6 du 24/11 : src_v2_sha c37367e9c9c3 relevé sur git archive de 384cef26,
# tête finale après la relecture de l'affichage (témoin : la même mesure sur 4e391892 rend 48e853905c25, l'empreinte servie) ;
# base, prompt et corpus inchangés. Code seul ; merger = mettre le lot en prod, sur go de Matteo
# (docs/couverture/fiches_justes/PROCEDURE-prod.md). C6 rejoué le 24/11 après le correctif de la désignation (FJ-04 du
# banc ciblé, d3cc6531) et la fusion de main (#353, docs seules) : src_v2_sha 6a1d911a1be7 sur git archive de 930740f9.
# B589 option B (ordre 2026-11-24-1805, branche feat/b589-fiches-recherche), C6 du 24/11 : src_v2_sha bf47623130a0
# relevé sur git archive de fb53e3aa (témoin : la même mesure sur main 0e86132e rend 6a1d911a1be7, l'empreinte servie) ;
# base, prompt et corpus inchangés. Code seul ; merger = mettre le lot en prod, sur go de Matteo
# (docs/couverture/fiches_recherche/CONCEPTION.md, section 4). C6 rejoué le 24/11 après les retouches de la relecture
# indépendante (bloquant 1, points 2 à 4) : src_v2_sha cb1c83b87520 sur git archive de 4798d1ec (même témoin sur main).
# Option A (part réservée seule, validée par Matteo, 16015) : src_v2_sha 5f8f322f4f4c sur git archive de 77fbf619 ; puis,
# commentaires corrigés (D4 n'interdit que de mêler ; AST sans docstrings identique, SUITE.md du lot) : src_v2_sha
# ce6cfdaf490a sur git archive de 41614cb4 (même témoin sur main).
# B733, programmes homonymes d'une même école (ordre 2026-11-29-1626, docs/couverture/b733/RAPPORT.md) : src_v2_sha
# 673597207c53 sur git archive de c51b37b3 (même mesure sur main a8f8cbfe : ce6cfdaf490a) ; base NEUVE 9956b97769a3,
# empreinte canonique fa27712ecab1 (avant 6c6761484548, 32ea3ed05ef4 : deux colonnes du nom Parcoursup dans formation,
# rien d'autre). À merger avec l'envoi de la base sur le volume et la variable ORIENTIA_BASE_C_PATH, jamais avant.
# Train 2026-12-01 (B733, B722, B725, B704, B724, B763 ; ordres 2026-11-30-0815 et 0820, docs/couverture/train-2026-12-01/
# RAPPORT.md) : C6 de l'ensemble, src_v2_sha 5948278ef695 relevé sur git archive de 97192b25 (témoin : la même mesure sur
# main a8f8cbfe rend ce6cfdaf490a, l'empreinte servie) ; base 9956b97769a3 de B733, prompt et corpus inchangés. Avant
# lui 5dbdc299bdc3 (a039f6c2), changé par une docstring seule (AST sans docstrings identique) ; les relevés de B722
# (248e8941337d) et de B733 seul (673597207c53) sont caducs.
# Correctif métiers, image de prod (ordre 2026-11-30-1855, docs/prod/2026-11-30-metiers-image/) : src_v2_sha cc1b698171e1
# relevé sur git archive de e871344f (témoin : la même mesure sur main f66bcd1d rend 5948278ef695, l'empreinte servie) ;
# seul src/v2/metiers.py change (marques du lot 4 lues dans src/collect/marques_lot4.py) ; base, prompt et corpus
# inchangés. Code seul : merger = mettre en prod, seulement sur go de Matteo.
ATTENDU_V2W = {**ATTENDU_V2V, "src_v2_sha": "cc1b698171e1", "prompt_fichier_sha": "b76f2e49189e",
               "corpus_sha": "1c66a8112920", "base_sha256": "9956b97769a318af47e045b14d452d46e0bc3fe120d5d4d14897f144337bcaa0"}
# v2x (consigne v12, ordre 2026-11-30-1950, Claudette 2 ; PROPOSITION, rien de servi sans la validation par Matteo du
# texte exact) : la v2w dont la consigne passe à la v12 (l.7, 24, 47) et la consigne du résumé porte B418 ; corpus de la
# v2w. Assemblée au train « vérité » (ordre 2026-11-30-2035, décision de Jarvis du 30/11) : rendu du train, rendu
# vérité 2 et base NEUVE 06178b961537 / ca11f5e2d50d ; src_v2_sha relevé sur git archive de l'arbre final (C6 de
# l'ensemble). Ce code sert la v2x, et elle seule : la v2w refuse de démarrer (`src_v2_sha`, prompt et base changés).
# Variante b du train (ordre 2026-12-01-0110, branche train/verite-2026-12-01-b) : le train plus le rendu vérité 3 de
# Claudette 2 (B794, B795 ; fusion de feat/rendu-verite-3 13458d39) ; src_v2_sha 065efc7eb2ae relevé sur git archive
# de la fusion 4debd465 (témoin : la même mesure sur le train 099e6ff8 rend a1db3e94d7d1) ; consigne, base et corpus
# de la v2x inchangés.
# Assemblage final (ordre 2026-12-01-0832, branche train/verite-2026-12-01-final, décisions de Matteo 16166 à
# 16177) : la variante b, la consigne v12 au texte VALIDÉ (4e8134864012, reportée de feat/consigne-v12 25aa692c) et
# la définition simple de « formation sélective » servie (B780) ; src_v2_sha b9a222bd037c relevé sur git archive de
# b45fc3e7 (témoin : la même mesure sur e6b2ed9a rend 065efc7eb2ae) ; base et corpus inchangés.
# B784 (ordre 2026-12-01-0950) : ligne d'effectif inconnu devant les parts de 2023 et 2024 à 0 admis en 2025
# (lire_fiche) ; src_v2_sha 1df4e873b122 relevé sur git archive de cce4f04e (témoin : la même mesure sur c9ede76b rend
# b9a222bd037c) ; consigne, base et corpus inchangés.
# B810, phrases d'attente (ordre 2026-12-02-1030, branche fix/phrases-attente) : src/v2/phrases.py et la boucle du
# pipeline ; src_v2_sha b7c935009469 relevé sur git archive de 540839f3, branche fix/phrases-attente-b (avant : cda446cc836a sur
# 66a9d07a, puis les trois phrases validées en 16302 passées dans VALIDEES ; témoin : la même mesure sur ff3f0451 rend
# 1df4e873b122) ; consigne, base et corpus inchangés. M1 (ordre 2026-12-03-1124) : src/v2/insertion_m1.py et
# mentions_master.json, puis le bloc national et mentions_licence.json ; src_v2_sha 52851797606f relevé sur git archive de
# 9b665fdb, branche feat/m1-phrases-moteur (avant : b7c935009469 ; témoin : la même mesure sur 6c8f86cc rend b7c935009469,
# sur 39e0e805, avant le bloc national, 37e9a414a097). Lot 3 M1, BTS (ordre 2026-12-10-1750) : phrases InserJeunes dans
# insertion_m1.py et outils.py ; src_v2_sha 68034864815e relevé sur git archive de 6fe574b6, branche docs/m1-bts-phrases
# (avant : 52851797606f ; témoin : la même mesure sur d0c6412d rend 52851797606f). B860 (ordre 2026-12-10-2040) : deux
# séries d'un BTS nommées, table src/v2/bts_series_noms.json ; src_v2_sha eaa9c4fb6c80 relevé sur git archive de 1650269e,
# branche feat/bts-series-noms (avant : 68034864815e ; témoin : la même mesure sur 4d02223c rend 68034864815e).
ATTENDU_V2X = {**ATTENDU_V2W, "src_v2_sha": "eaa9c4fb6c80", "prompt_fichier_sha": "4e8134864012",
               "base_sha256": "06178b961537b7092955fea730f485aa1fdb39925ad8c3a7da847f9977d9ee7e"}
ATTENDU = ATTENDU_V2X   # la version servie par ce code
# Empreintes de la v2h servie en prod depuis le 05/10 20h52 (contrat Métiers v0.4 ter, Matteo 11567 ; code
# `1bcaad534375` de main 97413b24, recalculé sur `git archive origin/main` le 07/10, par Jarvis puis par moi). Ce code ne les produit pas : la v2h
# refuse de démarrer ici (B1). Gardées pour la trace et pour que le refus nomme ce qu'il attendait.
ATTENDU_V2H = {**ATTENDU_V2I, "src_v2_sha": "1bcaad534375", "prompt_fichier_sha": "380505e5c9ff"}


def avec_memoire() -> bool:
    """v2w (CONTRAT-memoire v1.4) : profil de départ, proposition et oui écrit, `ma_liste`, bloc de mémoire, consigne v11."""
    return VERSION in ("v2w", "v2x")


def avec_fil() -> bool:
    """Filtre domaines, suites, C4 : v2g à v2j. Lu à l'appel (une version changée en test doit être vue)."""
    return VERSION in ("v2g", "v2h", "v2i", "v2j", "v2k", "v2l", "v2n", "v2o", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x")


def avec_metiers() -> bool:
    """Outil metiers : v2h à v2j."""
    return VERSION in ("v2h", "v2i", "v2j", "v2k", "v2l", "v2n", "v2o", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x")


def avec_sources_par_lien() -> bool:
    """Contrat Métiers v0.6 : enregistrements cités [[id]], rendus par le code, contrôles de fait : v2i et v2j."""
    return VERSION in ("v2i", "v2j", "v2k", "v2l", "v2n", "v2o", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x")


def avec_lot_v2() -> bool:
    """Lot v2 : routeur à trois niveaux et aide ajoutée par le code (12275, 12305), lecture d'office (M5) : v2j."""
    return VERSION in ("v2j", "v2k", "v2l", "v2n", "v2o", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x")


def avec_perimetre() -> bool:
    """v2n, v2p, v2r et v2s (lot 1 éco-gestion, B119) : phrase de périmètre calculée depuis la base, prompt v8."""
    return VERSION in ("v2n", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x")


def avec_l4() -> bool:
    """v2s (train P2, B221) : types du lot L4 filtrables."""
    return VERSION in ("v2s", "v2t", "v2v", "v2w", "v2x")


def avec_vitesse() -> bool:
    """v2o, v2p et v2r (lot vitesse) : liste d'outils compactée (L2) ; le plafond avec repli (L3) seulement si
    `PLAFOND_ACTIF` (éteint depuis le banc du 26/10)."""
    return VERSION in ("v2o", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x")


def horloge_date():
    """v2l, C1 : l'horloge de la note de date (None avant la v2l : pas de note). La date du jour à Paris ; figée par
    ORIENTIA_DATE_FIGEE (AAAA-MM-JJ) pour un banc, qui l'écrit dans sa REGLE. Jamais posée en prod."""
    if VERSION not in ("v2l", "v2n", "v2o", "v2p", "v2r", "v2s", "v2t", "v2v", "v2w", "v2x"):
        return None
    from datetime import date

    from src.v2.pipeline import date_de_paris
    figee = os.environ.get("ORIENTIA_DATE_FIGEE")
    if figee:
        jour = date.fromisoformat(figee)
        return lambda: jour
    return date_de_paris


def attendu() -> dict:
    """Les empreintes exigées de la version servie."""
    if VERSION not in VERSIONS:
        raise V2Indisponible(f"ORIENTIA_V2_VERSION={VERSION!r} inconnue ; connues : {', '.join(VERSIONS)}")
    return {"v2x": ATTENDU_V2X, "v2w": ATTENDU_V2W, "v2v": ATTENDU_V2V, "v2t": ATTENDU_V2T, "v2s": ATTENDU_V2S, "v2r": ATTENDU_V2R, "v2p": ATTENDU_V2P, "v2o": ATTENDU_V2O, "v2n": ATTENDU_V2N, "v2l": ATTENDU_V2L, "v2k": ATTENDU_V2K, "v2j": ATTENDU_V2J, "v2i": ATTENDU_V2I, "v2h": ATTENDU_V2H, "v2g": ATTENDU_V2G, "v2f": ATTENDU_V2F}[VERSION]


ID_CONVERSATION = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
HEARTBEAT_S = 15.0
SABOTAGES = ("garde_reponse_vide", "verrou_absent", "empreinte_ignoree", "formations_apres_token",
             "coupure_sans_releve", "fin_apres_flux_non_journalisee", "verrou_sujet_absent", "historique_non_borne",
             "avis_perdu", "texte_non_note", "lecteur_coupe_producteur", "garde_infinie", "avis_quitte",
             "reprise_sans_sujet", "trace_outils_absente", "trace_outils_id_faux")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in SABOTAGES else None


def chemin_base() -> Path:
    """`ORIENTIA_BASE_C_PATH` (le volume en prod), sinon le chemin du dépôt."""
    brut = os.environ.get("ORIENTIA_BASE_C_PATH")
    return Path(brut) if brut else RACINE / "data/processed/base_etape_c.sqlite"


def sha_src_v2(dossier: Path = RACINE / "src/v2") -> str:
    """Même calcul que `V2.empreinte()` du lanceur (`src/eval/multiversion/versions/v2.py`) ; l'égalité des deux est
    testée (`tests/api/test_v2_route.py`)."""
    paquet = hashlib.sha256()
    for p in sorted(dossier.glob("*")):
        if p.is_file() and p.suffix in (".py", ".json"):
            paquet.update(p.name.encode() + p.read_bytes())
    return paquet.hexdigest()[:12]


def _sha256_fichier(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


class V2Indisponible(RuntimeError):
    pass


def verifier_empreintes(base: Path) -> dict:
    """Contrôle tout ce que le v2 lit avant de le servir. Lève `V2Indisponible` à la première différence."""
    if os.environ.get("ORIENTIA_SABOTAGE_V2"):
        raise V2Indisponible("ORIENTIA_SABOTAGE_V2 est posée : un levier de test ne doit jamais tourner en prod")
    if os.environ.get("ORIENTIA_SABOTAGE_ROUTEUR"):
        raise V2Indisponible("ORIENTIA_SABOTAGE_ROUTEUR est posée : un levier de test ne doit jamais tourner en prod")
    from src.v2 import connaissance as kn
    from src.v2 import prompt as prompts
    mesure = {"src_v2_sha": sha_src_v2(), "prompt_fichier_sha": prompts.SHAS_FICHIER[prompt_version()][:12]}
    if not base.exists():
        raise V2Indisponible(f"base C absente : {base}")
    mesure["base_sha256"] = _sha256_fichier(base)
    if kn.SEUIL_COSINUS is None:
        raise V2Indisponible("SEUIL_COSINUS non réglé")
    erreurs = kn.controler_corpus()
    if erreurs:
        raise V2Indisponible(f"corpus de procédures en défaut : {erreurs[:3]}")
    mesure["corpus_sha"] = hashlib.sha256((kn.CORPUS_DEFAUT / "sections.jsonl").read_bytes()).hexdigest()[:12]
    ecarts = [f"{k} = {mesure[k][:12]} au lieu de {v[:12]}" for k, v in attendu().items() if mesure.get(k) != v]
    if ecarts and _sabotage() != "empreinte_ignoree":
        raise V2Indisponible("ce n'est pas le cerveau mesuré : " + " ; ".join(ecarts))
    if avec_lot_v2() and not ecarts:
        # Matteo 12283 : le nombre de formations que cite la fiche « Comment je fonctionne » est celui de la base servie
        # (après le contrôle des empreintes : une base qui n'est pas la base mesurée est refusée d'abord).
        import sqlite3
        with sqlite3.connect(f"file:{base}?mode=ro", uri=True) as con:
            ecart = kn.ecart_compte_fiche(kn.Corpus(), con)
        if ecart:
            raise V2Indisponible(f"fiche « Comment je fonctionne » : {ecart}")
    return mesure


def fabrique_mistral(outils, choix_cerveau: dict | None = None, mode_verificateur: str = "actif",
                     echeance_s: float | None = None) -> Callable[[], tuple[Any, Any]]:
    """Un client compté et un pipeline par fil : `ClientCompte` n'a qu'un relevé et `Pipeline` garde l'échéance du tour
    en cours dans un attribut, donc ni l'un ni l'autre ne se partage entre deux tours simultanés.

    Cerveau chez Scaleway (`src/api/cerveau.py`, ordre 2026-10-20-1015) : `ClientCerveau` et le nom de modèle de
    Scaleway, passé au paramètre `modele` du pipeline ; `src/v2` ne change pas. Chez Mistral : le client d'avant, sauf
    avec `ORIENTIA_CERVEAU_SECOURS=scaleway` (ordre 2026-11-24-0720) : `ClientCerveau` à principal Mistral, le pipeline
    demande le nom de Mistral et Scaleway rejoue un appel refusé.
    Mode du vérificateur (`src/api/mode_verificateur.py`) et échéance du tour (`src/api/limite_tour.py`) : passés tels
    quels au pipeline, lus au démarrage par `demarrer`."""
    from mistralai.client import Mistral

    import httpx

    from src.api import cerveau
    from src.api.flux_mistral import TransportFluxMistral
    from src.api.flux_scaleway import TransportFlux
    from src.eval.multiversion.comptage import ClientCompte
    from src.v2.pipeline import ECHEANCE_S, MODELE, PLAFOND_ACTIF, PLAFOND_SORTIE, SERVEUR, TIMEOUT_MS, Pipeline

    cle = os.environ.get("MISTRAL_API_KEY")
    if not cle:
        raise V2Indisponible("MISTRAL_API_KEY absente")
    c = choix_cerveau or cerveau.choix()
    scaleway = c["actif"] == "scaleway"
    # Ordre 2026-11-24-0720 : Mistral principal, Scaleway en secours, sur `ORIENTIA_CERVEAU_SECOURS=scaleway` seulement.
    avec_secours = scaleway or c.get("secours") == "scaleway"
    cle_scaleway = os.environ.get("SCALEWAY_API_KEY") if avec_secours else None
    # Lot 2 (ordre 2026-12-03-0027) : relance de Mistral avant la bascule, `ORIENTIA_CERVEAU_RELANCE`, éteinte par défaut.
    relances = cerveau.relance()["relances"]

    def fabriquer():
        # B685 : sous Mistral principal avec Scaleway en secours, le cerveau chez Mistral passe en flux (silence et débit
        # minimal) ; le filtre et l'embedding traversent le transport tels quels. Mistral en secours de Scaleway : rien
        # derrière lui, client d'avant.
        flux_mistral = TransportFluxMistral() if avec_secours and not scaleway else None
        sdk = Mistral(api_key=cle, server_url=SERVEUR, timeout_ms=TIMEOUT_MS,
                      **({"client": httpx.Client(follow_redirects=True, transport=flux_mistral)} if flux_mistral else {}))
        if avec_secours:
            # B172 : l'appel à Scaleway passe en flux sous le SDK, pour basculer sur un fournisseur muet (principal ou
            # secours).
            flux = TransportFlux()
            client = cerveau.ClientCerveau(sdk, Mistral(api_key=cle_scaleway, server_url=cerveau.SERVEUR_SCALEWAY,
                                                        timeout_ms=TIMEOUT_MS,
                                                        client=httpx.Client(follow_redirects=True, transport=flux)),
                                           flux=flux, principal=c["actif"], flux_mistral=flux_mistral,
                                           relances=relances)
        else:
            client = ClientCompte(sdk)
        return client, Pipeline(client, outils=outils, prompt=prompt_version(),
                                echeance_s=ECHEANCE_S if echeance_s is None else echeance_s, connaissance=True,
                                conversation=True, fil=avec_fil(), metiers=avec_metiers(),
                                sources_par_lien=avec_sources_par_lien(), routeur_v2j=avec_lot_v2(),
                                lecture_office=avec_lot_v2(), date_du_jour=horloge_date(),
                                modele=cerveau.MODELE_SCALEWAY if scaleway else MODELE, compact=avec_vitesse(),
                                plafond_sortie=PLAFOND_SORTIE if avec_vitesse() and PLAFOND_ACTIF else None,
                                verificateur=mode_verificateur, memoire=avec_memoire())
    return fabriquer


def cout_usd(usage: dict) -> float | None:
    from src.eval.battery.config import PRICES
    total = 0.0
    for modele, u in usage.items():
        if modele not in PRICES:
            return None
        pin, pout = PRICES[modele]
        total += (u.get("entree", 0) * pin + u.get("sortie", 0) * pout) / 1e6
    return round(total, 6)


@dataclass
class ServiceV2:
    outils: Any
    fabriquer: Callable[[], tuple[Any, Any]]
    memoire: Any
    empreinte: dict
    # Fournisseur du cerveau (`src/api/cerveau.py`, `choix()`), lu au démarrage ; Mistral par défaut.
    cerveau: dict = field(default_factory=lambda: {"demande": "mistral", "actif": "mistral", "secours": None,
                                                                   "anomalie": None})
    # Mode du vérificateur (`src/api/mode_verificateur.py`, `choix()`), lu au démarrage ; actif par défaut.
    verificateur: dict = field(default_factory=lambda: {"demande": "actif", "mode": "actif", "anomalie": None})
    # Limite du tour (`src/api/limite_tour.py`, `choix()`), lue au démarrage ; 120 s et 150 s par défaut.
    limite: dict = field(default_factory=lambda: {"demande": None, "echeance_s": 120.0, "route_s": 150.0, "anomalie": None})
    # Comptage et copies (ordre 2026-11-12-1319) : conversations souillées et thème des tours, 2 h, en mémoire seulement.
    relecture: Any = field(default_factory=lambda: __import__("src.relecture.copie", fromlist=["Memoire"]).Memoire())
    _local: threading.local = field(default_factory=threading.local)
    _occupees: set = field(default_factory=set)
    _sujets: set = field(default_factory=set)
    _verrou: threading.Lock = field(default_factory=threading.Lock)
    # Contrat de reprise, 3 : les tours lisibles par une reprise, par `tour_id`, purgés après la garde (interrupteur allumé).
    gardes: OrderedDict = field(default_factory=OrderedDict)

    def fil(self) -> tuple[Any, Any]:
        if getattr(self._local, "pipeline", None) is None:
            self._local.client, self._local.pipeline = self.fabriquer()
        return self._local.client, self._local.pipeline

    def prendre(self, cid: str) -> bool:
        with self._verrou:
            if cid in self._occupees and _sabotage() != "verrou_absent":
                return False
            self._occupees.add(cid)
            return True

    def rendre(self, cid: str) -> None:
        with self._verrou:
            self._occupees.discard(cid)

    def prendre_sujet(self, sujet: str) -> bool:
        """Une question à la fois par compte (contrat comptes, section 2.3) : changer de conversation ne contourne plus le verrou."""
        with self._verrou:
            if sujet in self._sujets and _sabotage() != "verrou_sujet_absent":
                return False
            self._sujets.add(sujet)
            return True

    def rendre_sujet(self, sujet: str) -> None:
        with self._verrou:
            self._sujets.discard(sujet)

    def sante(self) -> dict:
        """`modele` et `serveur` (dans l'empreinte) restent le cerveau mesuré et le serveur Mistral (filtre, embedding,
        secours) ; le fournisseur qui sert le cerveau est dans `cerveau`, puis le mode du vérificateur dans
        `verificateur`, puis la limite du tour dans `limite_tour`, ajoutés en dernier (ordre des clés gardé)."""
        from src.api import cerveau, limite_tour, mode_verificateur
        return {"ok": True, "version": VERSION, **self.empreinte, "memoire_ttl_s": self.memoire.ttl_s,
                "conversations_actives": len(self.memoire), "instances_attendues": 1,
                "cerveau": cerveau.sante(self.cerveau), "verificateur": mode_verificateur.sante(self.verificateur),
                "limite_tour": limite_tour.sante(self.limite)}


def demarrer() -> ServiceV2:
    """Construit le service v2 de prod. Lève `V2Indisponible` si une empreinte ou un fichier manque."""
    from src.api import cerveau, limite_tour, mode_verificateur
    from src.v2 import connaissance as kn
    from src.v2.conversations import Memoire
    from src.v2.outils import Outils
    from src.v2.pipeline import MODELE, MODELE_FILTRE, SERVEUR

    choix_cerveau = cerveau.choix()
    if choix_cerveau["anomalie"]:
        logger.warning("v2 : cerveau servi par Mistral : %s", choix_cerveau["anomalie"])
    if cerveau.relance()["anomalie"]:
        logger.warning("v2 : %s", cerveau.relance()["anomalie"])
    choix_verificateur = mode_verificateur.choix()
    if choix_verificateur["anomalie"]:
        logger.warning("v2 : vérificateur en mode actif : %s", choix_verificateur["anomalie"])
    choix_limite = limite_tour.choix()
    if choix_limite["anomalie"]:
        logger.warning("v2 : limite du tour : %s", choix_limite["anomalie"])
    base = chemin_base()
    mesure = verifier_empreintes(base)
    outils = Outils(chemin_base=base, conversation=True, fil=avec_fil(), l4=avec_l4())
    if avec_metiers():
        outils.activer_metiers(v06=avec_sources_par_lien())
    if avec_lot_v2():
        outils.activer_lot_v2()
    if avec_memoire():
        outils.activer_memoire()
        outils.activer_licence_pro()     # licence pro à part entière (Matteo 15610), en v2w seulement
    if avec_perimetre():
        outils.activer_perimetre()
    outils.corpus.index_semantique()          # refuse un index d'une autre version du corpus (comme v2e6)
    empreinte = {"modele": MODELE, "modele_filtre": MODELE_FILTRE, "serveur": SERVEUR, "prompt": prompt_version(),
                 "prompt_fichier_sha": mesure["prompt_fichier_sha"], "src_v2_sha": mesure["src_v2_sha"],
                 "base_sha_fichier": mesure["base_sha256"][:12], "corpus_sha": mesure["corpus_sha"],
                 "config_index": outils.corpus.config_index, "seuil_cosinus": kn.SEUIL_COSINUS}
    manifeste = base.with_name("base_etape_c.manifest.json")
    if manifeste.exists():
        empreinte["base_empreinte"] = json.loads(manifeste.read_text(encoding="utf-8"))["sortie"]["empreinte_canonique"][:12]
    return ServiceV2(outils=outils, fabriquer=fabrique_mistral(outils, choix_cerveau, choix_verificateur["mode"],
                                                               choix_limite["echeance_s"]),
                     memoire=Memoire(), empreinte=empreinte, cerveau=choix_cerveau, verificateur=choix_verificateur,
                     limite=choix_limite)


# ───────────────────────────── Flux SSE ─────────────────────────────


def trame(payload: dict) -> bytes:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n".encode("utf-8")


KEEPALIVE = b": keepalive\n\n"


def trame_etape(e: dict) -> bytes:
    """`etape` avant l'outil (champ `texte` inchangé, lu par le front de prod ; `n` et `outil` ajoutés), `etape_fin`
    après (contrat d'interface v1.1, section 3.2)."""
    if e.get("moment") == "fin":
        return trame({"type": "etape_fin", "n": e.get("n"), "trouve": e.get("trouve"), "erreur": e.get("erreur"),
                      "texte": e.get("texte") or ""})
    return trame({k: v for k, v in {"type": "etape", "texte": e.get("texte") or "", "n": e.get("n"),
                                    "outil": e.get("outil")}.items() if v is not None})


def sources_de(r: dict, outils) -> list[dict]:
    """Trame `sources` v1.1 (CONTRAT-forme-lotB 3.2) : une entrée par formation, chaque source nommée."""
    from src.api import forme
    corpus = outils.corpus if hasattr(type(outils), "corpus") else None
    sources_corpus = getattr(corpus, "sources", None) if corpus is not None else None
    return forme.sources(r, _connexion(outils), sources_corpus if isinstance(sources_corpus, dict) else {},
                         getattr(outils, "par_id", None))


def _connexion(outils):
    """Connexion du fil à la base C (`Outils.base`), ou None pour une doublure de test sans base."""
    base = getattr(type(outils), "base", None)
    return outils.base.con if isinstance(base, property) else None


def empreinte_conversation(cid: str) -> str:
    return hashlib.sha256(cid.encode("utf-8")).hexdigest()[:8]


@dataclass
class Tour:
    tache: Any
    file: asyncio.Queue
    t0: float
    # Relevé du tour, posé par son fil : le flux le journalise même quand il coupe le tour (ordre 2026-10-26-1100).
    releve: Any = None
    # Contrat comptes : billet et réservation du tour (None : tour lancé hors du serveur, doublures de test d'avant).
    contexte: "ContexteTour | None" = None
    cout_usd: float | None = None
    fin: str | None = None      # normale, erreur, quitte, mur, aide_seule ; posée par le flux, ou `quitte` s'il est parti
    texte_envoye: bool = False  # la trame de la réponse est partie : un élève parti ensuite l'a reçue (décision 14329)
    erreur: str | None = None
    avis_parti: bool = False
    question: str | None = None     # pour la copie (contrat v2, C) : jamais écrite, oubliée avec le tour
    texte_lu: str | None = None     # le texte de la trame `token`, tel que l'élève l'a lu
    scope: Any = None           # ce que le filtre a dit, noté par la garde : survit à un tour qui casse sans trace
    etat: Any = None            # v2w : l'état de la conversation, pour noter l'avis sûr et préparer l'envoi de mémoire
    tour_memoire: Any = None    # v2w : contexte de mémoire du tour (src/v2/memoire.py), après le tour
    # Contrat de reprise, 3 : trames rangées par le producteur, lues par un ou plusieurs lecteurs (premier envoi, reprises).
    cid: str | None = None
    request_id: str | None = None
    trames: list = field(default_factory=list)      # (genre, octets) ; genre : trame, token, terminale
    nouvelle: Any = None        # asyncio.Event remplacé à chaque trame rangée : réveille les lecteurs
    producteur: Any = None      # la tâche qui produit les trames
    fin_produite: str | None = None   # la fin que le producteur a constatée ; `fin` reste celle de l'avis
    termine: bool = False
    fini_a: float | None = None
    arrete: bool = False        # Arrêter de l'élève (route d'arrêt)
    lecteurs: int = 0


@dataclass
class ContexteTour:
    """Ce que le serveur sait du tour avant de le lancer. `sujet` et `tour_id` sont None sans billet (état `verifie`)."""
    reservation: Any
    budget: Any
    sujet: str | None = None
    tour_id: str | None = None
    avec_billet: bool = False
    sans_cerveau: bool = False
    relecture: bool = False         # bit du billet, déjà ramené à faux pour un visiteur ou un témoin (contrat v2, O1)
    classe: str | None = None
    # v2w (CONTRAT-memoire v1.5) : la mémoire lue par `src/api/memoire.py` (None : interrupteur coupé), et l'heure de
    # réception de la question (UTC, `le` de l'envoi, 5.2).
    memoire: Any = None
    le: str | None = None


# Historique repris après une perte d'état : 6 messages de 9 000 caractères font 54 000 caractères d'entrée par appel, pour
# n'importe quel identifiant de conversation (étude du 03/11, section 2.2). Borne totale, les plus récents d'abord.
HISTORIQUE_MAX_CARACTERES = 9_000


def borner_historique(history: list[dict]) -> list[dict]:
    if _sabotage() == "historique_non_borne":
        return history[-6:]
    garde: list[dict] = []
    reste = HISTORIQUE_MAX_CARACTERES
    for m in reversed(history[-6:]):
        if reste <= 0:
            break
        garde.insert(0, {"role": m["role"], "content": m["content"][-reste:]})
        reste -= len(garde[0]["content"])
    return garde


def cout_du_releve(releve: Any) -> float | None:
    """Coût facturé du relevé, tel que `_journal` l'écrit. None : un tarif manque, et le budget compte alors le maximum."""
    if releve is None:
        return 0.0
    from src.eval.multiversion.comptage import Releve, cout_facture
    instantane = Releve(appels=list(releve.appels))
    return cout_facture(instantane) if instantane.appels else cout_usd(releve.par_modele())


# Après la fin du fil, le flux finit en quelques instants s'il est encore lu. Passé ce délai, l'élève est parti sans que le
# générateur ait même été lu : l'avis part quand même.
DELAI_AVIS_QUITTE_S = 30.0


def tenter_avis(service: ServiceV2, tour: Tour, cid: str, force_quitte: bool = False) -> None:
    """Un seul avis par tour, quand le fil est fini ET que sa fin est connue (contrat comptes, section 4)."""
    from src.api import avis, garde_filtre
    c = tour.contexte
    if c is None or not c.avec_billet or tour.avis_parti or not tour.tache.done():
        return
    if tour.fin is None:
        if not force_quitte:
            return
        tour.fin = "quitte"
    tour.avis_parti = True
    if tour.fin == "quitte" and _sabotage() == "avis_perdu":
        return
    try:
        exc = None if tour.tache.cancelled() else tour.tache.exception()
        r = tour.tache.result()[0] if not tour.tache.cancelled() and exc is None else {}
        # Une panne après une détresse reste sensible : `PanneModele` garde la trace (lot C, pipeline.repondre).
        trace = r.get("trace") or getattr(exc, "trace", None) or {}
        champs = dict(tour_id=c.tour_id, sujet=c.sujet, fin=tour.fin, court_circuit=bool(trace.get("court_circuit")),
                      erreur=tour.erreur, secours=trace.get("secours") or "aucun", sensible=garde_filtre.sensible(trace, tour.scope),
                      texte_envoye=tour.texte_envoye,
                      cout_usd=tour.cout_usd, version=VERSION, latence_s=round(time.perf_counter() - tour.t0, 2))
        from src.relecture.classement import etat_relecture
        etat = etat_relecture()["etat"]
        if etat == "off":
            avis.envoyer(**champs)
        else:
            # Le classement est un appel au modèle : jamais sur la boucle, dans un fil, puis l'avis et la copie (contrat v2).
            threading.Thread(target=_relecture, args=(service, tour, cid, trace, champs, etat), daemon=True).start()
    except Exception:  # noqa: BLE001 (le site solde en panne après 10 minutes : jamais fatal)
        logger.exception("v2 : avis non envoyé (%s)", c.tour_id)


def _precedent(service: ServiceV2, tour: Tour, cid: str) -> str | None:
    """Le message de l'élève d'avant ce tour, dans la mémoire de 2 h (rien après une perte d'état)."""
    c = tour.contexte
    try:
        msgs = service.memoire.etat(f"{c.sujet}:{cid}" if c.sujet else cid).messages_eleve
    except Exception:  # noqa: BLE001 (sans mémoire, pas de reformulation)
        return None
    return msgs[-2] if len(msgs) >= 2 and msgs[-1] == tour.question else None


def _messages_eleve(service: ServiceV2, tour: Tour, cid: str) -> list[str] | None:
    """Tout ce que l'élève a écrit dans cette conversation et que Claire a pu lire : ses messages en mémoire et ceux de
    l'historique repris du front après une perte d'état. None si la mémoire est illisible : la copie ne part pas
    (ordre 2026-11-13-0921, la réponse ne suit plus que les messages de l'élève)."""
    c = tour.contexte
    try:
        etat = service.memoire.etat(f"{c.sujet}:{cid}" if c.sujet else cid)
        textes = [m.get("content") or "" for m in etat.historique if m.get("role") == "user"] + list(etat.messages_eleve)
    except Exception:  # noqa: BLE001 (dans le doute, pas de copie)
        return None
    return [t for i, t in enumerate(textes) if t and t not in textes[:i]]


def _relecture(service: ServiceV2, tour: Tour, cid: str, trace: dict, champs: dict, etat: str) -> None:
    """Dans un fil : classement (sauf crise, aide seule et identité ou salutation par regex), champs v2 de l'avis, thème
    et souillure notés, avis, puis la copie si l'avis est rendu 200 et que toutes les conditions tiennent."""
    from types import SimpleNamespace

    from src.api import avis
    from src.relecture import classement, comptage, copie
    try:
        c, scope = tour.contexte, tour.scope
        via = getattr(scope, "via", None)
        e3 = tour.fin == "aide_seule" or (champs["court_circuit"] and champs["sensible"])
        classe = {"theme": None, "sante": None, "reformulation": None}
        if not e3 and via not in ("regex_identity", "regex_greeting") and tour.question:
            classe, cout = classement.classer_tour(tour.question, _precedent(service, tour, cid))
            c.budget.compter(cout)
        lu = SimpleNamespace(via=via, **classe)
        v2 = comptage.champs_v2(trace, lu, tour.question or "", tour.fin, champs["court_circuit"], champs["sensible"])
        champs.update(v=2, **v2)
        service.relecture.noter_theme(c.tour_id, v2["theme"])
        conversation = f"{c.sujet}:{cid}" if c.sujet else cid
        souillee_avant = service.relecture.souillee(conversation)
        # Dans le doute, rien : un tour répondu sans avis du modèle sur la santé (classement en panne) compte comme santé.
        sante = v2["sante_ecartee"] or (not champs["court_circuit"] and classe["sante"] is None)
        if champs["sensible"] or v2["sante_ecartee"]:
            service.relecture.souiller(conversation)
        question, texte_lu, theme = tour.question or "", tour.texte_lu or "", v2["theme"]

        def suite(statut):
            _memoire_apres_avis(tour, statut, champs["sensible"], sante)
            if etat != "copie" or theme is None or not texte_lu or not copie.doit_copier(
                    etat, bool(os.environ.get("CLAIRIERE_COPIE_SECRET")), c.relecture, c.classe or "sans_compte",
                    champs["fin"], champs["court_circuit"], champs["sensible"], sante, souillee_avant, champs["erreur"], statut):
                return
            corps = copie.preparer(c.tour_id, question, texte_lu, trace, theme, v2["rien_trouve"], v2["reformulation"],
                                   champs["cout_usd"], champs["latence_s"], VERSION,
                                   precedents=_messages_eleve(service, tour, cid))
            if corps is not None:
                copie.envoyer(corps)
    except Exception:  # noqa: BLE001 (le comptage ne coûte jamais l'avis : il part en v1)
        logger.exception("v2 : comptage en échec (%s)", tour.contexte.tour_id)
        champs = {k: v for k, v in champs.items() if k in avis.CLES}
        champs.pop("v", None)
        suite = None
    avis.envoyer(synchrone=True, apres=suite, **champs)


def _memoire_apres_avis(tour: Tour, statut: int | None, sensible: bool, sante: bool) -> None:
    """v2w, dans le fil de l'avis (CONTRAT-memoire 5.1 et 5.5.3) : l'avis v2 rendu 200, sans `sensible` ni santé (doute =
    santé), rend ce tour « sûr » pour un oui écrit au tour suivant (condition 4) ; puis l'envoi de mémoire, s'il a lieu.
    Jamais fatal : la copie et l'avis ne dépendent pas de la mémoire."""
    try:
        c = tour.contexte
        if tour.etat is None or c is None or not c.tour_id:
            return
        if statut == 200 and not sensible and not sante:
            tour.etat.avis_surs.append(c.tour_id)
            del tour.etat.avis_surs[:-20]
        from src.api import memoire as mem
        if mem.doit_envoyer(c.memoire, tour.tour_memoire, statut, sensible, sante):
            # v1.6 : contrôle santé des valeurs nouvelles par le modèle, avant l'envoi ; coût compté au budget.
            cout = mem.controler_valeurs(tour.tour_memoire, tour.etat)
            if cout and c.budget is not None:
                c.budget.compter(cout)
            mem.envoyer(mem.corps_envoi(c.tour_id, c.le or "", tour.tour_memoire, tour.etat.profil.model_dump()))
    except Exception:  # noqa: BLE001
        logger.exception("v2 : mémoire après l'avis en échec (%s)", getattr(tour.contexte, "tour_id", None))


def lancer(service: ServiceV2, question: str, cid: str, history: list[dict] | None, contexte: ContexteTour | None = None) -> Tour:
    """Lance le tour dans un fil, AVANT que le flux ne soit lu. Le verrou de la conversation, pris par l'appelant, est
    rendu par ce fil à la fin du tour : même si le client part avant la première trame (générateur jamais lu), le tour
    va au bout et libère la conversation. Sans ça, une conversation resterait occupée jusqu'au redémarrage."""
    loop = asyncio.get_running_loop()
    file: asyncio.Queue = asyncio.Queue()

    def on_etape(e) -> None:
        # Pipeline du lot B : un dict {moment: debut|fin, ...} ; une doublure peut encore passer une phrase seule.
        e = e if isinstance(e, dict) else {"moment": "debut", "texte": e}
        loop.call_soon_threadsafe(file.put_nowait, ("etape", e))

    tour = Tour(tache=None, file=file, t0=time.perf_counter(), contexte=contexte, question=question, cid=cid)
    mode = contexte.reservation.mode if contexte is not None else "complet"

    def travail():
        pipeline = classifieur = garde = None
        try:
            client, pipeline = service.fil()
            releve = tour.releve = client.nouveau_releve()
            # Une conversation appartient à son sujet : le `conversation_id` se lit dans l'URL de l'élève, et il suffisait à recevoir son historique depuis un autre compte (revue du 05/11).
            # Sans sujet (état `verifie`), comme avant. Changer de sujet (inscription) reprend par l'historique du front : C4, ci-dessous.
            etat = service.memoire.etat(f"{contexte.sujet}:{cid}" if contexte is not None and contexte.sujet else cid)
            if history and not etat.historique and not etat.messages_eleve:
                # C4 = a : après une perte d'état (redémarrage, expiration), reprendre les 6 derniers messages du front.
                etat.historique = borner_historique(history)
            # Fournisseur de chaque appel au cerveau (`ClientCerveau`) ; None avec le client Mistral seul.
            fournisseurs = getattr(releve, "fournisseurs", None)
            if contexte is not None and contexte.avec_billet:
                # Contrat comptes, 3.3 : arrêt juste après le filtre, sans toucher à `src/v2`. Le pipeline est celui de ce fil. En `complet`, la garde note et laisse passer.
                from src.api.garde_filtre import GardeFiltre
                classifieur = pipeline.classifieur
                garde = pipeline.classifieur = GardeFiltre(classifieur, mode, contexte.sans_cerveau)
            elif mode != "complet":
                from src.api.garde_filtre import GardeFiltre
                classifieur = pipeline.classifieur
                garde = pipeline.classifieur = GardeFiltre(classifieur, mode)
            try:
                if getattr(pipeline, "memoire", False) is True:      # v2w : le pipeline construit avec la mémoire
                    from src.api import memoire as mem
                    m = mem.pour_le_cerveau(contexte.memoire if contexte is not None else None)
                    r = pipeline.repondre(question, etat, on_etape=on_etape, memoire=m)
                    tour.etat, tour.tour_memoire = etat, getattr(etat, "tour_memoire", None)
                else:
                    r = pipeline.repondre(question, etat, on_etape=on_etape)
            except ArretFiltre as arret:
                # Le pipeline a noté le message avant le filtre : il sort de la mémoire, le texte reste dans la barre de l'élève.
                if etat.messages_eleve and etat.messages_eleve[-1] == question:
                    etat.messages_eleve.pop()
                r = ({"reponse": "", "sources": [], "arret": "mur", "aide_mur": filtre_en_panne(arret.scope),
                      "trace": {"court_circuit": False, "arret": "mur"}}
                     if arret.arret == "mur" else resultat_aide_seule(question, arret.scope))
            except Exception as exc:
                exc.usage = releve.par_modele()      # une panne garde ce qu'elle a déjà consommé, pour le journal
                exc.fournisseurs = fournisseurs
                raise
            if fournisseurs is not None:
                r["fournisseurs_cerveau"] = fournisseurs
            if tour.tour_memoire is not None:
                # 5.5.3 : les propositions de ce tour attendent un oui au tour suivant ; le dernier tour servi est celui-ci.
                import uuid

                from src.v2 import memoire as vm
                vm.finir_tour(tour.tour_memoire, etat, (contexte.tour_id if contexte is not None else None)
                              or f"t{uuid.uuid4().hex[:20]}", r.get("reponse") or "")
            return r, releve.par_modele()
        finally:
            if classifieur is not None:
                pipeline.classifieur = classifieur
            if garde is not None:
                tour.scope = garde.scope
            service.rendre(cid)
            if contexte is not None:
                # À la vraie fin du fil, élève parti ou non : c'est le coût réel qui entre au budget.
                try:
                    tour.cout_usd = cout_du_releve(tour.releve)
                except Exception:  # noqa: BLE001 (coût illisible : `solder` compte alors le maximum, jamais zéro)
                    logger.exception("v2 : coût du tour illisible")
                    tour.cout_usd = None
                contexte.budget.solder(contexte.reservation, tour.cout_usd)
                if contexte.sujet:
                    service.rendre_sujet(contexte.sujet)

    tour.tache = asyncio.ensure_future(asyncio.to_thread(travail))
    if contexte is not None and contexte.avec_billet:
        def fin_du_fil(_t):
            tenter_avis(service, tour, cid)
            if tour.fin is None:
                loop.call_later(DELAI_AVIS_QUITTE_S, tenter_avis, service, tour, cid, True)
        tour.tache.add_done_callback(fin_du_fil)
    return tour


async def _trames_du_tour(service: ServiceV2, tour: Tour, cid: str, request_id: str, mesure_cout: bool = False):
    """Trames du contrat : `etape*` puis `sources`, `token`, `done` ; ou `etape*` puis `error`. Consommé par `produire`
    seulement, jamais par un client : un élève qui part ne referme plus ce générateur (contrat de reprise, 3)."""
    loop = asyncio.get_running_loop()
    tache, file, t0 = tour.tache, tour.file, tour.t0
    budget = service.limite["route_s"]      # lu au démarrage (`src/api/limite_tour.py`), au-dessus de l'échéance
    fin = loop.time() + budget
    try:
        while True:
            reste = fin - loop.time()
            if reste <= 0:
                yield trame({"type": "error", "error": f"Stream exceeded {budget}s total budget.",
                             "code": "ORIENTIA_TIMEOUT", "request_id": request_id})
                tour.fin_produite, tour.erreur = "erreur", "ORIENTIA_TIMEOUT"
                if _sabotage() == "coupure_sans_releve":
                    _journal(request_id, cid, t0, erreur="ORIENTIA_TIMEOUT")
                else:
                    _journal(request_id, cid, t0, erreur="ORIENTIA_TIMEOUT", releve=tour.releve)
                return
            attente = asyncio.ensure_future(file.get())
            fait, _ = await asyncio.wait({attente, tache}, timeout=min(HEARTBEAT_S, reste),
                                         return_when=asyncio.FIRST_COMPLETED)
            if attente in fait:
                yield trame_etape(attente.result()[1])
                continue
            attente.cancel()
            if tache in fait:
                break
            yield KEEPALIVE
        while not file.empty():
            yield trame_etape(file.get_nowait()[1])
        try:
            r, usage = tache.result()
        except Exception as exc:  # noqa: BLE001 (fin de flux : l'erreur devient une trame)
            from src.v2.pipeline import PanneModele
            code = "MODELE_EN_PANNE" if isinstance(exc, PanneModele) else "INTERNAL"
            logger.exception("v2 : tour en échec (%s)", request_id)
            yield trame({"type": "error", "error": "Le modèle n'a pas répondu." if code == "MODELE_EN_PANNE"
                         else str(exc)[:200], "code": code, "request_id": request_id})
            tour.fin_produite, tour.erreur = "erreur", code
            _journal(request_id, cid, t0, usage=getattr(exc, "usage", None), erreur=code,
                     fournisseurs=getattr(exc, "fournisseurs", None), releve=tour.releve, tour_memoire=tour.tour_memoire)
            return
        if r.get("arret") == "mur":
            # Contrat comptes, 3.2 : trame terminale, comme `error`. Le moteur n'a rien appelé d'autre que le filtre.
            reservation = tour.contexte.reservation
            code_mur = ("PAUSE" if reservation.mode == "pause"
                        else "COMPTE_REQUIS" if reservation.classe == "sans_compte" else "QUOTA_EPUISE")
            tour.fin_produite = "mur"
            yield trame({"type": "mur", "code": code_mur, "motif": reservation.motif if reservation.mode == "pause" else None,
                         "aide": bool(r.get("aide_mur")), "request_id": request_id})
            _journal(request_id, cid, t0, r=r, usage=usage, releve=tour.releve, tour_memoire=tour.tour_memoire)
            return
        texte = (r.get("reponse") or "").strip()
        if not texte and _sabotage() != "garde_reponse_vide":
            yield trame({"type": "error", "error": "Réponse vide.", "code": "REPONSE_VIDE", "request_id": request_id})
            tour.fin_produite, tour.erreur = "erreur", "REPONSE_VIDE"
            _journal(request_id, cid, t0, r=r, usage=usage, erreur="REPONSE_VIDE", releve=tour.releve,
                     tour_memoire=tour.tour_memoire)
            return
        trace = r["trace"] = r.get("trace") or {}
        from src.api import clairiere, forme, garde_rendu
        from src.v2.pipeline import resume_verificateur
        # B174 : ni raisonnement du modèle ni bloc « Sources » écrit par lui ; sinon le secours du code, avant tout ce
        # qui lit le texte ou la trace (formations, sources, verification, journal).
        texte = garde_rendu.appliquer(texte, trace, getattr(service.outils, "par_id", None))
        con = _connexion(service.outils)
        bloc = forme.formations(trace, con) if con is not None else None
        yield trame({"type": "sources", "sources": sources_de(r, service.outils)})
        if bloc and _sabotage() != "formations_apres_token":
            yield trame(bloc)
        # `texte_envoye` est posé par le lecteur qui cède cette trame (`lire`) : produite n'est pas envoyée.
        tour.texte_lu = texte
        yield trame({"type": "token", "content": texte})
        if bloc and _sabotage() == "formations_apres_token":
            yield trame(bloc)
        fin_tour = {"type": "done", "latency_ms": round((time.perf_counter() - t0) * 1000, 1), "conversation_id": cid,
                    "version": VERSION, "secours": trace.get("secours") or "aucun",
                    "court_circuit": bool(trace.get("court_circuit")), "verification": forme.verification(trace, texte)}
        if avec_lot_v2():
            # 12275, 12305 : l'aide ajoutée par le code (déjà dans le texte), aussi en champ pour le front (14/10).
            fin_tour["aide"] = r.get("aide")
        # Refonte Clairière (contrats C1 à C4, src/api/clairiere.py) : AJOUTS seulement ; `aide` et `verification`
        # gardent leurs clés et leurs valeurs, et ne gagnent des clés que pour le site Clairière.
        # Une panne de l'ajout ne coupe jamais le tour : la trame `done` d'avant part telle quelle (repli du site).
        try:
            corpus = service.outils.corpus if hasattr(type(service.outils), "corpus") else None
            ajout = clairiere.champs(trace, fin_tour.get("aide"), fin_tour["verification"], request_id, con,
                                     getattr(corpus, "sources", None) if corpus is not None else None)
        except Exception:  # noqa: BLE001 (ajout facultatif : journalisé, jamais fatal)
            logger.exception("v2 : champs Clairière non calculés (%s)", request_id)
            ajout = {}
        if "aide" not in fin_tour:
            ajout.pop("aide", None)
        fin_tour.update(ajout)
        if tour.contexte is not None and tour.contexte.avec_billet:
            from src.api.garde_filtre import sensible
            fin_tour["sensible"] = sensible(trace, tour.scope)   # contrat comptes, 3.2 : seulement avec un billet
        if tour.contexte is not None and tour.contexte.memoire is not None:
            # CONTRAT-memoire 5.3 : marques d'affichage seulement ; absent tant que ORIENTIA_MEMOIRE est coupée (M-F0).
            from src.api import memoire as mem
            from src.api.garde_filtre import sensible as _sensible
            fin_tour["memoire"] = mem.done_memoire(tour.contexte.memoire, tour.tour_memoire, _sensible(trace, tour.scope))
        if mesure_cout:
            # Fumée plafonnée (CONTRAT-prod, section 8) : le coût du tour, seulement pour qui le demande avec la clé.
            fin_tour["cout_usd"] = cout_usd(usage)
            fin_tour["fournisseurs_cerveau"] = r.get("fournisseurs_cerveau")
            fin_tour["profil_champs"] = sorted(k for k, v in (trace.get("profil_apres") or {}).items() if v)
            fin_tour["garanties"] = {"adosses": trace.get("garantie_adosses"), "citations": trace.get("garantie_citations")}
            fin_tour["verificateur"] = resume_verificateur(trace)   # ordre 2026-11-02-1515 : le mode dit comment les lire
            if avec_fil():
                # Re-banc F3 (CONTRAT-F2, section 6) : C4 compté à part, et les appels d'outils avec leurs arguments
                # (filtre domaines, suites). Mesure seulement, jamais dans la trame d'un élève.
                fin_tour["fil"] = {
                    "garantie_suites": trace.get("garantie_suites"), "c4_declenche": trace.get("c4_declenche", False),
                    "c4_seul": trace.get("c4_seul", False), "suites_nommees": trace.get("suites_nommees"),
                    "phrases_retirees": trace.get("phrases_retirees"),
                    "appels": [{"nom": o.get("nom"), "arguments": o.get("arguments"), "erreur": o.get("erreur")}
                               for o in trace.get("outils") or []]}
            if avec_metiers():
                # Banc de A à Z (contrat Métiers, section 10) : C5 et les métiers rendus par l'outil. Mesure seulement.
                fin_tour["metiers"] = {
                    "garantie_metiers": trace.get("garantie_metiers"), "c5_declenche": trace.get("c5_declenche", False),
                    "metiers_nommes": trace.get("metiers_nommes"),
                    "metiers_rendus": [m for o in trace.get("outils") or [] if o.get("nom") == "metiers"
                                       for m in ((o.get("meta") or {}).get("metiers") or [])],
                    # v0.4 (banc ciblé) : chaque appel avec ce qu'il a rendu, fausses absences, attribution ajoutée.
                    "appels": [{"arguments": o.get("arguments"), "nb": (o.get("meta") or {}).get("nb"),
                                "candidats": (o.get("meta") or {}).get("candidats"),
                                "caracteres": len(o.get("texte") or ""), "erreur": o.get("erreur")}
                               for o in trace.get("outils") or [] if o.get("nom") == "metiers"],
                    # v2i (ordre 2026-10-07-1423, C6) : les contrôles v0.6 qui ont déclenché la réécriture ; c5 n'existe
                    # plus en v2i (toujours False dans le journal du banc du 07/10).
                    **({"f06_declenche": trace.get("f06_declenche") or []} if avec_sources_par_lien() else {}),
                    "fausses_absences": [x["phrase"] for x in
                                         (trace.get("verification_finale") or {}).get("fausses_absences") or []],
                    "attribution_ajoutee": trace.get("attribution_ajoutee", False),
                    "sens_ajoute": trace.get("sens_ajoute", False),
                    "attribution_fautive": [x["phrase"] for x in
                                            (trace.get("verification_finale") or {}).get("attribution_fautive") or []]}
        tour.fin_produite = "aide_seule" if trace.get("arret") == "aide_seule" else "normale"
        yield trame(fin_tour)
        _journal(request_id, cid, t0, r=r, usage=usage, releve=tour.releve, tour_memoire=tour.tour_memoire)
    finally:
        # Trame terminale produite alors que le fil tourne encore : la limite de la route l'a coupé. Le fil ne s'annule pas
        # (`asyncio.to_thread`) : il va au bout et consomme encore ; sa fin écrit une seconde ligne, avec tout ce que le
        # tour a consommé (ordre 2026-10-26-1100).
        if not tache.done() and _sabotage() != "fin_apres_flux_non_journalisee":
            tache.add_done_callback(lambda t: _journal_fin_apres_flux(t, request_id, cid, tour))


# ── Contrat de reprise (docs/reprise/CONTRACT.md) : producteur, lecteurs, garde ─────────────────────────────────────

GARDE_REPRISE_S = 7200.0        # 3 : la durée de l'état de travail du moteur (`conversations.TTL_DEFAUT_S`)
MAX_GARDES = 5000               # borne de mémoire, supposée comme `conversations.MAX_CONVERSATIONS` (aucune mesure de charge)
TRAME_ARRETE = "ARRETE"


def reprise_active() -> bool:
    """`ORIENTIA_REPRISE` : `on` allume la reprise et l'avis à la fin du producteur ; absente ou autre valeur : comportement
    d'avant (contrat, 2). Lue à chaque appel : un changement de variable passe par un redéploiement de toute façon."""
    return (os.environ.get("ORIENTIA_REPRISE") or "").strip() == "on"


def garde_reprise_s() -> float:
    brut = os.environ.get("ORIENTIA_REPRISE_GARDE_S")
    return float(brut) if brut else GARDE_REPRISE_S


def _genre(octets: bytes) -> str:
    try:
        t = json.loads(octets[len(b"data: "):].decode("utf-8")).get("type")
    except (ValueError, UnicodeDecodeError, AttributeError):
        return "trame"
    return "token" if t == "token" else "terminale" if t in ("done", "error", "mur") else "trame"


def _signaler(tour: Tour) -> None:
    ev, tour.nouvelle = tour.nouvelle, asyncio.Event()
    if ev is not None:
        ev.set()


async def produire(service: ServiceV2, tour: Tour, cid: str, request_id: str, mesure_cout: bool = False) -> None:
    """Range chaque trame du tour, qu'un lecteur soit là ou non (contrat, 3). Interrupteur allumé, l'avis part à la fin
    réelle avec la fin produite : un élève parti avant la fin donne `normale` (choix 1 A de Matteo, 15539)."""
    try:
        async for octets in _trames_du_tour(service, tour, cid, request_id, mesure_cout):
            if octets == KEEPALIVE:
                continue
            tour.trames.append((_genre(octets), octets))
            _signaler(tour)
    except asyncio.CancelledError:
        if tour.fin_produite is None:
            tour.fin_produite, tour.erreur = "erreur", tour.erreur or "INTERNAL"
    except Exception:  # noqa: BLE001 (le producteur ne tombe jamais sans trame terminale)
        logger.exception("v2 : producteur du tour en échec (%s)", request_id)
        if tour.fin_produite is None:
            tour.fin_produite, tour.erreur = "erreur", tour.erreur or "INTERNAL"
            tour.trames.append(("terminale", trame({"type": "error", "error": "Erreur interne.", "code": "INTERNAL",
                                                   "request_id": request_id})))
    finally:
        tour.termine, tour.fini_a = True, time.monotonic()
        _signaler(tour)
        if reprise_active():
            sans_lecteur = tour.lecteurs == 0 and _sabotage() == "avis_quitte"
            tour.fin = "quitte" if tour.arrete or sans_lecteur else (tour.fin_produite or "erreur")
            if tour.lecteurs == 0:
                tenter_avis(service, tour, cid)
            else:
                # Un lecteur est là : l'avis attend qu'il ait cédé ses trames (`lire`), pour que `texte_envoye` dise vrai.
                # Secours : un lecteur qui ne finirait jamais ne retient pas l'avis plus que le délai d'un élève parti.
                asyncio.get_running_loop().call_later(DELAI_AVIS_QUITTE_S, tenter_avis, service, tour, cid)


async def lire(service: ServiceV2, tour: Tour, cid: str, reprise: bool = False):
    """Un lecteur : toutes les trames rangées depuis la première, puis les suivantes, keepalive pendant les silences.
    Fermé, il ne touche ni au producteur ni au fil. Interrupteur coupé, c'est lui qui pose la fin de l'avis, comme
    l'ancien `flux` : `quitte` s'il se ferme avant la trame terminale."""
    i, fin_vue = 0, False
    tour.lecteurs += 1
    try:
        while True:
            while i < len(tour.trames) and not tour.arrete:
                genre, octets = tour.trames[i]
                i += 1
                # Avant le `yield` : le générateur peut se refermer à cet endroit même, une fois la trame livrée.
                if genre == "token" and _sabotage() != "texte_non_note":
                    tour.texte_envoye = True
                if genre == "terminale":
                    fin_vue = True
                    if not reprise_active():
                        tour.fin = tour.fin_produite
                yield octets
                if genre == "terminale":
                    return
            if tour.arrete:
                fin_vue = True
                yield trame({"type": "error", "error": "Arrêté.", "code": TRAME_ARRETE, "request_id": tour.request_id})
                return
            if tour.termine:
                return
            ev = tour.nouvelle
            try:
                await asyncio.wait_for(ev.wait(), HEARTBEAT_S)
            except asyncio.TimeoutError:
                yield KEEPALIVE
    finally:
        tour.lecteurs -= 1
        if not fin_vue:
            logger.info(json.dumps({"route": "/v2/answer/reprise" if reprise else "/v2/answer/stream",
                                    "request_id": tour.request_id, "evenement": "lecteur_ferme_avant_la_fin",
                                    "trames_cedees": i}))
            if _sabotage() == "lecteur_coupe_producteur" and tour.producteur is not None:
                tour.producteur.cancel()
        if not reprise_active():
            if tour.fin is None:
                tour.fin = "quitte"
            tenter_avis(service, tour, cid)
        elif tour.termine and tour.lecteurs == 0:
            tenter_avis(service, tour, cid)       # le dernier lecteur présent à la fin du tour a fini : l'avis part


def demarrer_production(service: ServiceV2, tour: Tour, cid: str, request_id: str, mesure_cout: bool = False) -> None:
    """Lance le producteur une fois, et garde le tour pour une reprise si l'interrupteur est allumé."""
    if tour.producteur is not None:
        return
    tour.cid, tour.request_id, tour.nouvelle = cid, request_id, asyncio.Event()
    tour.producteur = asyncio.ensure_future(produire(service, tour, cid, request_id, mesure_cout))
    tid = tour.contexte.tour_id if tour.contexte is not None else None
    if tid and reprise_active():
        with service._verrou:
            service.gardes[tid] = tour
            service.gardes.move_to_end(tid)
            while len(service.gardes) > MAX_GARDES:
                service.gardes.popitem(last=False)


def flux(service: ServiceV2, tour: Tour, cid: str, request_id: str, mesure_cout: bool = False):
    """Le flux du premier envoi : le producteur est lancé ici, avant toute lecture, et le flux rendu n'en est qu'un
    lecteur. Un élève qui part ferme son lecteur ; le tour, lui, va au bout (contrat de reprise, 1 et 3)."""
    demarrer_production(service, tour, cid, request_id, mesure_cout)
    return lire(service, tour, cid)


def retrouver(service: ServiceV2, tour_id: str) -> Tour | None:
    """Le tour gardé, ou None (inconnu, purgé après la garde, ou moteur redémarré). Purge paresseuse (contrat, 3)."""
    maintenant, garde = time.monotonic(), garde_reprise_s()
    with service._verrou:
        if _sabotage() != "garde_infinie":
            for k in [k for k, t in service.gardes.items() if t.termine and t.fini_a is not None and maintenant - t.fini_a > garde]:
                del service.gardes[k]
        return service.gardes.get(tour_id)


def _journal_fin_apres_flux(tache, request_id: str, cid: str, tour: Tour) -> None:
    if tache.cancelled():
        return
    try:
        exc = tache.exception()
        r, usage = (None, getattr(exc, "usage", None)) if exc is not None else tache.result()
        _journal(request_id, cid, tour.t0, r=r, usage=usage, releve=tour.releve, tour_memoire=tour.tour_memoire,
                 erreur=type(exc).__name__ if exc is not None else None, evenement="fin_apres_le_flux")
    except Exception:  # noqa: BLE001 (journal d'un tour déjà rendu : jamais fatal)
        logger.exception("v2 : fin du tour non journalisée (%s)", request_id)


def appels_cerveau(releve) -> list[dict] | None:
    """Une entrée par appel au cerveau, dans l'ordre. Cerveau chez Scaleway : `releve.fournisseurs` (`ClientCerveau`),
    échecs et secours compris. Mistral seul (`ClientCompte`, client d'avant gardé tel quel, garantie B4 de
    `tests/api/test_cerveau.py`) : les appels aboutis du relevé ; un appel en échec n'y laisse pas de trace."""
    if releve is None:
        return None
    fournisseurs = getattr(releve, "fournisseurs", None)
    if fournisseurs is not None:
        return list(fournisseurs)
    from src.v2.pipeline import MODELE
    return [{"fournisseur": "mistral", "secondes": a.secondes, "entree": a.entree, "cache": a.cache, "sortie": a.sortie,
             "raisonnement": a.raisonnement, "fin": a.fin}
            for a in list(releve.appels) if a.modele == MODELE and a.type == "complete"]


CHAMPS_CERVEAU = ("fournisseur", "secondes", "echec", "secours", "motif", "relance")


def relances_du_tour(cerveau_: list | None) -> list[dict] | None:
    """Lot 2 (ordre 2026-12-03-0027) : une entrée par relance de Mistral dans le tour, de quoi mesurer le gain réel après
    allumage. `perdu_s` : l'appel muet (ou lent, sous la règle de #384, avant la correction du 03/12) qui l'a
    provoquée ; `secondes` : la relance ; `issue` : `repartie`, ou le motif de son échec (suivi de la bascule chez le
    secours, ou d'une erreur remontée au pipeline ; `ReadTimeout` : coupée par son délai, depuis le 03/12). None sans relance :
    interrupteur éteint, la ligne du tour garde sa forme d'avant."""
    out = []
    for i, x in enumerate(cerveau_ or []):
        if x.get("relance"):
            avant = cerveau_[i - 1] if i else {}
            out.append({"perdu_s": avant.get("secondes"), "motif": avant.get("echec"), "secondes": x.get("secondes"),
                        "issue": x.get("echec") or "repartie"})
    return out or None


def _journal(request_id: str, cid: str, t0: float, r: dict | None = None, usage: dict | None = None,
             erreur: str | None = None, fournisseurs: list | None = None, releve: Any = None,
             evenement: str | None = None, tour_memoire: Any = None) -> None:
    """Une ligne par tour, sans la question ni la réponse (CONTRAT-interface-v2, section 6). Un tour qui finit après son
    flux en écrit une seconde, `evenement` = `fin_apres_le_flux`."""
    from src.eval.multiversion.comptage import Releve, cout_facture
    from src.v2.pipeline import resume_verificateur
    trace = (r or {}).get("trace") or {}
    instantane = appels = None
    try:
        if releve is not None:
            # Copie : le fil d'un tour coupé écrit encore dans le relevé pendant qu'on le lit.
            instantane = Releve(appels=list(releve.appels))
            usage = usage or instantane.par_modele()
            if fournisseurs is None:
                fournisseurs = getattr(releve, "fournisseurs", None)
        appels = appels_cerveau(releve)
    except Exception:  # noqa: BLE001 (le journal suit la trame `done` : un défaut du détail ne coupe jamais le tour)
        logger.exception("v2 : détail des appels non journalisé (%s)", request_id)
        instantane = appels = None
    cerveau_ = fournisseurs if fournisseurs is not None else (r or {}).get("fournisseurs_cerveau")
    outils_detail = liste = None
    try:
        # B844 (ordre 2026-12-03-0949) : chaque appel d'outil du tour, arguments filtrés, ids rendus, empreinte de la
        # sortie (`src/api/trace_outils.py`). Lu après la réponse : rien de ce que l'élève reçoit n'en dépend.
        from src.api import trace_outils
        if _sabotage() != "trace_outils_absente":
            outils_detail = trace_outils.appels_outils(trace if r is not None else None)
            if _sabotage() == "trace_outils_id_faux" and outils_detail:
                for a in outils_detail:
                    if a["ids"]:
                        a["ids"][0] = "psup:0"
                        break
        liste = trace_outils.liste_depart(tour_memoire)
    except Exception:  # noqa: BLE001 (comme le détail des appels : un défaut de la trace ne coupe jamais le journal)
        logger.exception("v2 : trace des outils non journalisée (%s)", request_id)
        outils_detail = liste = None
    logger.info(json.dumps({
        "route": "/v2/answer/stream", "request_id": request_id, "conversation": empreinte_conversation(cid),
        "version": VERSION, "latence_s": round(time.perf_counter() - t0, 2), "latences_pipeline": trace.get("latence_s"),
        "outils": len(trace.get("outils") or []), "secours": trace.get("secours") or "aucun",
        # v2o, L3 : appels coupés par le plafond puis rejoués en repli, et repli coupé à son tour (secours).
        "replis": len(trace.get("replis") or []), "repli_coupe": bool(trace.get("repli_coupe")),
        "court_circuit": bool(trace.get("court_circuit")), "garantie_adosses": trace.get("garantie_adosses"),
        "garantie_citations": trace.get("garantie_citations"),
        # Ordre 2026-11-02-1515 : mode du vérificateur, et ce qu'il a fait (actif) ou aurait fait (observation) ; des noms
        # de contrôles et des comptes, jamais du texte (`src/v2/pipeline.py`, `resume_verificateur`).
        "verificateur": resume_verificateur(trace),
        # Ordre 2026-11-02-1710 : l'échéance du tour (absente d'un tour en erreur avant le pipeline).
        "echeance_s": trace.get("echeance_s"),
        # B174 : motif de la garde de rendu quand elle a remplacé le texte du modèle (None sinon).
        "garde_rendu": trace.get("garde_rendu"),
        # Noms des champs du profil remplis, jamais leurs valeurs : de quoi vérifier la continuité (R2) sans rien
        # garder de ce que l'élève a dit.
        "profil_champs": sorted(k for k, v in (trace.get("profil_apres") or {}).items() if v),
        "usage": usage,
        "cout_usd": cout_usd(usage) if usage else None,
        # Au tarif facturé, l'entrée en cache au tarif cache (`config.PRICES_CACHE`). Aucun tarif cache pour glm-5.3 :
        # page des prix Scaleway relue le 26/10 (BACKLOG B143), le cache y est donc compté au plein tarif.
        "cout_facture_usd": cout_facture(instantane) if instantane is not None and instantane.appels else None,
        "erreur": erreur,
        # Ordre 2026-10-20-1015 : fournisseur de chaque appel au cerveau, échecs et secours compris (None : Mistral seul).
        # Forme d'avant gardée ; le détail de chaque appel est dans `appels`.
        "cerveau": None if cerveau_ is None else [{k: x[k] for k in CHAMPS_CERVEAU if k in x} for x in cerveau_],
        # Ordre 2026-10-26-1100 : une entrée par appel au cerveau, dans l'ordre (fournisseur, secondes, entree, cache,
        # sortie, raisonnement, fin, et echec, secours, motif) ; None sans relevé.
        "appels": appels,
        # Lot 2 : la relance de Mistral avant la bascule, seulement quand il y en a eu une (sinon, ligne d'avant).
        **({"relance": rl} if (rl := relances_du_tour(cerveau_)) else {}),
        **({"evenement": evenement} if evenement else {})},
        ensure_ascii=False))
    if outils_detail is not None or liste is not None:
        # B844 : une seconde ligne, à part, pour garder celle du tour telle que ses lecteurs la lisent (filtre sur
        # `route`) et sous sa taille d'avant ; jointure par `request_id`. Mesure du 03/12
        # (`docs/verite/trace-outils/MESURE.md`) : 2 979 octets pour un tour de 9 appels, contre 1 915 octets en médiane
        # et 3 691 au plus pour la ligne du tour (journal du 01/12, 83 tours).
        logger.info(json.dumps({"trace": "outils", "request_id": request_id, "conversation": empreinte_conversation(cid),
                                "version": VERSION, "outils_detail": outils_detail, "liste_depart": liste,
                                **({"evenement": evenement} if evenement else {})}, ensure_ascii=False))
