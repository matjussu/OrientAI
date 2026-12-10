"""Les outils du cerveau v2 (CONTRAT-etape3, sections 3 et 4) : enveloppes de `src/base_c/outils.py` + 3 nouveaux.

Chaque outil = un modèle Pydantic (`extra="forbid"`) : son schéma JSON est la description envoyée au modèle, et il
valide ce que le modèle renvoie. Une valeur hors liste lève une erreur qui nomme les valeurs admises les plus proches.
`src/base_c/outils.py` n'est pas modifié.

Chaque exécution rend un `Resultat` : le texte que voit le modèle (format C du banc E, `src/eval/format_d.py`), et
les valeurs chiffrées de ce texte, structurées (valeur, unité, fiche, clé, source), que le vérificateur consulte.

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `essentiel_tout` : toute la fiche est rendue par défaut ;
- `definitions_supprimees` : `lire_fiche` à plusieurs fiches ne donne plus aucune définition (au lieu d'une par notion) ;
- `intitule_sous_chaine` : `intitule_contient` retrouve le motif n'importe où dans un mot (« ciel » dans « distanciel »).
- `cs_intitule_prefiltre` : un intitulé qui nomme un certificat de spécialisation repasse par le pré-filtre par mot
  (suite du rebanc B16, B.2) ;
- `catalogue_non_compacte` : le catalogue de la v2o part tel que pydantic le produit (lot vitesse, L2).
- `poursuites_sans_attribution` : les poursuites Onisep de `lire_fiche` perdent l'attribution et la réserve (vague 2).

Relecture de l'affichage de la prod (ordre 2026-11-17-2011, docs/catalogue/revue/RAPPORT-relecture-prod.md), un levier
par mécanisme corrigé :
- `suites_sans_onisep` (M11) : `suites` d'une fiche hors de l'annexe ignore ses poursuites Onisep et rend la phrase figée
  d'avant (« seules les licences rangées en maths... ») ;
- `mention_master_exacte` (M11, G8-05) : les masters de la base comptés par égalité exacte de la mention (pluriel compris).
- `comparer_cout_sans_objet` (M7) : `comparer` écrit « sans objet » pour un coût inconnu, gratuit ou publié autrement, et
  ne dit rien d'une fiche qui n'a aucun chiffre comparé.
- `alternance_critere_tu` (M1, M3) : « Existe en alternance » rendu « oui » ou « non » nus, liens d'apprentissage sans
  la marque « même établissement » ou « autre établissement de la commune ».
- `ligne_sans_type` (M6b, M6e, M6g) : la ligne de liste et l'en-tête de `comparer` sans la LAS, le bachelor, la
  spécialité, l'apprentissage, ni la marque des homonymes.
- `master_formation_minimale` (M14) : le bloc des métiers par les masters compatibles d'une licence (src/v2/metiers.py)
  dit « est la formation minimale » sans le niveau d'accès du métier ;
- `chaines_hors_cible` (M10a, M10f) : la chaîne des écoles d'art servie au type « ecole_art », et les règles du travail
  social servies à tous ses diplômes (src/v2/chaines_l4.py) ;
- `las_compte_national` (M6a) : « Aucun PASS à cet endroit, mais 463 LAS » sans lieu résolu ;
- `sante_ligatures_perdues` (M6a) : la normalisation du chemin santé perd « œ » (« Schœlcher » devient « schlcher ») ;
- `intitule_exact_apres` (M6h) : à score égal, `trouver_formation` départage par id, l'intitulé exact après sa voisine ;
- `duree_repartition` (M12b, M12c) : la ligne « Diplôme » rend la répartition nationale des durées et « niveau de sortie :
  bac + 1 » pour les CS (src/v2/metiers.py) ;
- `dauphine_avant` (M18) : « en apprentissage » dans l'en-tête d'une fiche du site d'une université, intitulés d'UE et
  de métiers non rendus, dates de candidature sans la mention de l'année absente ;
- `jargon_moteur_avant` (M19, part moteur) : « N autres chiffres » sans la ligne de coût non disponible, « sa fiche en
  cite N » (src/v2/metiers.py), le type brut « (autre) » dans `suites` ;
- `departement_none` (M20) : l'en-tête d'une fiche sans département écrit « <commune> (None) » (src/eval/format_d.py).

Étape 5 (docs/cerveau/etape5/CONTRAT-etape5.md, choix E5-2 à E5-4), seulement quand `conversation=True` (version v2e5) :
`mettre_a_jour_profil` prend le schéma `MettreAJourProfilE5`, enregistre ce qui est valide quand une valeur est refusée,
et résout `zone_visee`. Leviers :
- `appel_entier_refuse` : une valeur refusée fait refuser tout l'appel (comportement des étapes 3 à 6) ;
- `zone_ignoree` : la zone visée n'est pas enregistrée.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import threading
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src.base_c import outils as bc
from src.collect.communes import cle_nom
from src.collect.insertion import norme_libelle
from src.eval import format_d as fd
from src.eval.format_d import INSERTION_RENDUE, Formats
from src.v2 import insertion_m1 as m1
from src.v2.profil import MaListe, MettreAJourMemoire, MettreAJourProfil, MettreAJourProfilE5

SIGLES = {k: v for k, v in json.loads((Path(__file__).with_name("sigles.json")).read_text(encoding="utf-8")).items()
          if not k.startswith("_")}
# B75 (ordre 2026-10-13-1117) : sigles de diplôme tirés de la base par `python -m src.collect.sigles_base src/v2` ; la
# table relue à la main (SIGLES) garde la main. Mesure du 13/10 (docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md, M2) :
# « MIASHS » en département 59 rendait 0 des licences de Lille, « STAPS » près de Toulouse ratait psup:48327.
SIGLES_BASE = {k: v["lectures"] for k, v in json.loads(
    (Path(__file__).with_name("sigles_base.json")).read_text(encoding="utf-8"))["sigles"].items() if k not in SIGLES}

# Essentiel de `lire_fiche` (CONTRAT-etape3 section 4, choix C1 et C2 de Matteo du 25/09, Telegram 10783). Mesure :
# `python -m src.eval.essentiel_fiche`, qui importe cette constante.
ESSENTIEL = frozenset({
    "taux_acces", "places", "capacite_accueil", "repartition_admis_bac_general", "repartition_admis_bac_techno",
    "repartition_admis_bac_pro", "candidats_ont_postule",
    "passage_mmopk_1_ou_2_ans_national", "passage_pass_las_ensemble_national", "sante.reforme_2027",
    "insertion",
    # Lot insertion (D4, D7) : le chiffre national de la mention sort avec l'insertion de la fiche, dit national.
    "insertion_nationale_emploi_salarie_fr", "insertion_nationale_sortants", "insertion_nationale_poursuivants",
    # Relecture d'affichage V3b (18/11, point 2) : les trois parts nationales et l'effectif suivi, déclarés à la place du taux.
    "insertion_nationale.part_emploi_salarie_fr", "insertion_nationale.part_poursuite", "insertion_nationale.part_autre",
    "insertion_nationale.suivis",
    # M1, bloc national (ordre 2026-12-03-1124) : les nombres écrits par la phrase nationale, déclarés à la place des parts.
    "insertion_nationale.taux_emploi_salarie_fr_12m", "insertion_nationale.diplomes_suivis",
    "insertion_nationale.effectif_sortants", "insertion_nationale.en_emploi_salarie_fr",
    "insertion_nationale.poursuite_sur_10", "insertion_nationale.effectif_poursuivants",
    # Recette v2t, R1 du 30/10 (K-T4, Q6) : la capacité dite par l'université sort avec celle de MonMaster, côte à côte ;
    # rangée dans « autres chiffres », elle n'était jamais lue (RAPPORT_R1.md de results/multiversion/2026-10-30_recette_v2t).
    "site_capacite",
})
# Notions comparées par défaut par `comparer` : les chiffres de l'essentiel.
COMPARER_DEFAUT = ("taux_acces", "places", "capacite_accueil", "repartition_admis_bac_general",
                   "repartition_admis_bac_techno", "repartition_admis_bac_pro", "candidats_ont_postule")
# B77 (ordre 2026-10-13-1117, décision de contenu de Matteo 12275 : le coût est une question constante des parents).
# Mesure du 13/10 : V-SAN-08.0, l'ISRP Paris porte 11 780 € par an en base et `comparer` ne le rendait pas. Une ligne
# n'est écrite que si l'une des fiches comparées porte la notion : une comparaison sans coût en base est inchangée.
COMPARER_COUT = ("cout.droits_inscription_eur", "cout.scolarite_annuel_eur", "cout.scolarite_total_eur")
UNITE_VERIF = {"%": "pct", "EUR": "eur", "places": "places", "candidats": "effectif", "candidatures": "effectif",
               "propositions": "effectif", "admis": "effectif", "vœux": "effectif", "étudiants": "effectif",
               # Lot insertion : effectifs nationaux d'une mention (sortants, poursuivants), nombres déclarés au vérificateur.
               "diplômés": "effectif"}
INSERTION_UNITE = {"%": "pct", "euros": "eur", "diplômés": "effectif"}   # unités de `format_d.INSERTION_RENDUE`
AUTRES_MAX = 12
# Train P2 (B241, décision de Jarvis du 28/10 : on informe le modèle de l'ensemble au lieu de corriger sa prose) : bornes
# de l'ensemble lu. Recette P1 : « les formations paramédicales publiques coûtent entre 0 et 175 € par an », tiré de 3
# fiches lues (V-SAN-20.0) alors que psup:26013 (ergothérapie, publique) est à 1 709 € ; « 2 sur 3 dans le meilleur des
# cas » pour des BTS dont une fiche lue était à 3 sur 4 (BTS électrotechnique à Marseille). Champs : ceux que les deux
# témoins généralisent, plus le taux d'accès. Recherche : sur TOUT l'ensemble filtré ; lecture : sur les fiches lues.
BORNES_RECHERCHE = (("cout.scolarite_annuel_eur", None, "coût de scolarité annuel", "eur", "€"),
                    ("taux_acces", "2025", "taux d'accès (session 2025)", "pct", "%"))
BORNES_LECTURE = (("cout.scolarite_annuel_eur", "coût de scolarité annuel", "€"),
                  ("taux_acces@2025", "taux d'accès (session 2025)", "%"),
                  ("insertion.taux_emploi_6m", "taux d'emploi à 6 mois", "%"),
                  ("insertion.taux_emploi_12m", "taux d'emploi à 12 mois, de ceux qui arrêtent leurs études", "%"))
# trouver_formation, filtre commune : dans la commune ou à moins de ce rayon de son centre. Mesure du palier 1 (25/09) :
# les formations de l'Université Grenoble Alpes sont à Saint-Martin-d'Hères, l'élève et le modèle écrivent « Grenoble »
# (F-NINF-21 et F-NSAN-10 : 0 candidat). Amendement v2 du contrat, section 3.
RAYON_COMMUNE_KM = 20.0
# Train P2 (B240) : une commune française ne désigne jamais un campus à l'étranger. Avec une commune, les fiches À
# L'ÉTRANGER (lieu en département « 99 ») du MÊME établissement (identifiant Paysage, jamais le nom ni l'UAI) qu'une fiche
# montrée, toutes deux au score plein, sont signalées, au plus AILLEURS_MAX. Mesure du 28/10 (recette P1, E12) :
# `commune: Paris` écartait les campus de Londres et de Madrid de Dauphine (psup:25819, psup:25818), d'UAI et de nom
# différents, de même Paysage C6Ps7. Étendu aux autres communes de France, le signal partait sur 30 des 171 appels réels
# avec commune des bancs d'octobre (« BUT informatique » à Montreuil : Orsay, Cergy, Fontainebleau), où le filtre fait ce
# que l'élève demande (docs/couverture/p2/mesures/b240_appels_reels.json).
AILLEURS_MAX = 5
# B490/B577 (ordre 2026-11-30-2035, texte validé par Matteo, Telegram 16137) : les parts « parmi les admis » (liste de la
# mesure M8, docs/catalogue/revue/relecture-prod/mesures/M8_*.py) d'une formation à moins de 10 admis en 2025 se lisent comme
# un trait de la formation (« 0 % de filles, 67 % sans mention » pour 3 élèves, psup:30821). Une ligne le dit en tête des
# parts. Le nombre d'admis est `admis_bilan_final` de la session 2025 (en base, non montré au modèle). Seuil : un choix de
# Matteo, pas une mesure. Relevé du 30/11 sur la base 9956b97769a3 : voir ref/train-verite-2026-12-01/bruts/b490_*.
PARTS_ADMIS = ("part_boursiers", "part_femmes", "part_meme_academie", "part_mention_ab", "part_mention_b",
               "part_mention_sans_mention", "part_mention_tb", "part_mention_tbf", "part_neobacheliers", "part_admis_debut_pp")
SEUIL_PETIT_EFFECTIF = 10
SESSION_ADMIS = "2025"
PHRASE_PETIT_EFFECTIF = ("- Ces parts portent sur {n} admis en 2025 : sur un si petit nombre, une part ne décrit pas la "
                         "formation.")
# B784 (ordre 2026-12-01-0950, texte retenu par Jarvis) : une fiche à 0 admis en 2025 n'a aucune part de 2025, mais peut
# montrer des parts de 2023 ou 2024, et la base n'a pas leur effectif. Mesure du 01/12 sur la base 06178b961537 :
# `admis_bilan_final` n'existe que pour 2025 (0 ligne en 2023 et 2024 ; Parcoursup le publie, `acc_tot`, non repris) ;
# 82 fiches à 0 admis en 2025, dont 54 avec une part de 2023 ou 2024. Levier `parts_anciennes_sans_effectif_muettes`.
PHRASE_SANS_ADMIS_2025 = ("- Aucun admis en 2025 : les parts de 2023 et 2024 ci-dessous sont données sans leur nombre "
                          "d'admis, que nous n'avons pas repris.")


def ligne_petit_effectif(con, fid: str) -> str | None:
    """La ligne de B490 ou celle de B784, ou None (10 admis et plus, nombre inconnu, leviers `parts_sans_effectif` et
    `parts_anciennes_sans_effectif_muettes`)."""
    if sabotage() == "parts_sans_effectif":
        return None
    r = con.execute("SELECT valeur_num FROM valeur WHERE id = ? AND champ = 'admis_bilan_final' AND session = ? "
                    "AND statut = 'disponible' AND valeur_num IS NOT NULL", (fid, SESSION_ADMIS)).fetchone()
    if r is None or r[0] >= SEUIL_PETIT_EFFECTIF:
        return None
    # La phrase de B490 parle des parts de 2025 : sans aucune part 2025, elle ne sort pas (« portent sur 0 admis en 2025 »
    # au-dessus de parts de 2023 ou 2024 était faux, relevé du 30/11). La ligne de B784 prend alors sa place, à 0 admis
    # seulement (« Aucun admis » serait faux de 1 à 9) et s'il reste une part de 2023 ou 2024 à montrer.
    q = ",".join("?" * len(PARTS_ADMIS))
    if con.execute(f"SELECT 1 FROM valeur WHERE id = ? AND session = ? AND statut = 'disponible' AND champ IN ({q}) "
                   "LIMIT 1", (fid, SESSION_ADMIS, *PARTS_ADMIS)).fetchone() is None:
        if r[0] != 0 or sabotage() == "parts_anciennes_sans_effectif_muettes":
            return None
        if con.execute(f"SELECT 1 FROM valeur WHERE id = ? AND session IN ('2023', '2024') AND statut = 'disponible' "
                       f"AND champ IN ({q}) LIMIT 1", (fid, *PARTS_ADMIS)).fetchone() is None:
            return None
        return PHRASE_SANS_ADMIS_2025
    return PHRASE_PETIT_EFFECTIF.format(n=_fr(r[0]))


# B496/B543 (ordre 2026-11-30-2035, texte retenu par Jarvis le 30/11) : InserJeunes publie pour certains BTS d'un lycée deux
# lignes de même libellé (dispositif, promotion, régime, établissement, diplôme), sous deux codes de formation (MEFSTAT11 en
# voie scolaire, code apprentissage), aux chiffres différents ; ce qui les distingue n'est pas établi (« diplôme rénové »
# reste une hypothèse, arbitrage du 18/11). Relevé du 30/11 sur la base 9956b97769a3 (M15 rejoué) : 66 fiches, 68 groupes,
# tous InserJeunes, BTS, exactement deux lignes, 34 en voie scolaire et 34 en apprentissage. La ligne ne sort que sous
# cette forme mesurée. Levier `insertion_deux_lignes_muette`.
PHRASE_DEUX_LIGNES = ("- La source (InserJeunes) publie deux lignes pour ce BTS en {regime} dans cet établissement, sous "
                      "deux codes de formation qu'elle ne nomme pas, avec des chiffres différents (les deux lignes "
                      "ci-dessus) : rien ne dit ce qui les distingue.")
CODES_INSERJEUNES = ("code_formation_mefstat11", "code_formation_apprentissage")


def deux_lignes_insertion(rendues: list[tuple[int, dict]], type_formation: str | None) -> list[tuple[int, dict]]:
    """Les groupes de B496 parmi les lignes d'insertion rendues : rend (index de la seconde ligne, ligne) par groupe dont les
    deux lignes sont rendues l'une sous l'autre."""
    if sabotage() == "insertion_deux_lignes_muette" or type_formation != "bts":
        return []
    groupes: dict[tuple, list[tuple[int, dict]]] = {}
    for i, lg in rendues:
        groupes.setdefault(tuple(lg.get(k) for k in ("dispositif", "promotion", "regime", "etablissement", "diplome")),
                           []).append((i, lg))
    out = []
    for cle, g in groupes.items():
        if cle[0] != "InserJeunes" or cle[2] not in ("voie scolaire", "apprentissage") or len(g) != 2 \
                or g[1][0] != g[0][0] + 1:
            continue
        codes = [json.loads(lg.get("perimetre_json") or "{}") for _, lg in g]
        cle_code = next((c for c in CODES_INSERJEUNES if all(c in x for x in codes)), None)
        chiffres = [tuple(lg.get(c) for c in ("taux_emploi_6m", "taux_emploi_12m", "taux_poursuite_etudes",
                                              "taux_emploi_salarie_fr_12m")) for _, lg in g]
        if cle_code and codes[0][cle_code] != codes[1][cle_code] and chiffres[0] != chiffres[1]:
            out.append(g[1])
    return out


# Taux d'accès (ordre 2026-11-30-2035). Les testeurs de Matteo ne comprenaient pas l'explication « en clair » de la base
# (« la part des candidats classés jusqu'au rang du dernier appelé… », champ `taux_acces`). Phrase Parcoursup validée par
# Matteo (Telegram 16149), au mot près ; seul N change : la valeur de la session la plus récente de la fiche, écrite comme
# sur la ligne (arbitrage de Jarvis du 30/11 : jamais « N % » littéral, une définition par espace, rien sans valeur).
TAUX_ACCES_PSUP = ("Sur tous les candidats qui ont postulé à cette formation, N % ont reçu une proposition d'admission, ou "
                   "en auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont "
                   "refusée.")
# Master (MonMaster : rang du dernier appelé rapporté aux candidatures) : PROPOSITION de Claudette 1, acceptée par Jarvis
# comme proposition le 30/11, À VALIDER PAR MATTEO. Texte neuf pour l'élève : à changer ici seul (et dans
# data/reference/champs_etape_c.csv, que tests/test_train_verite.py compare).
TAUX_ACCES_MASTER = ("Sur toutes les candidatures reçues par cette formation, N % ont reçu une proposition d'admission, ou "
                     "en auraient reçu une si le candidat n'était pas déjà parti ailleurs. Certains l'ont acceptée, d'autres "
                     "l'ont refusée.")


def ligne_taux_acces(f, entrees: list[tuple[str, dict]], sources: list[str], definir: bool, espace: str) -> str:
    """La ligne du taux d'accès, avec la définition de son espace en place de celle de la base. Levier
    `taux_acces_definition_avant` (la définition « en clair » de la base, commune aux deux espaces)."""
    from src.eval.format_d import _definition_courte
    ligne = f._ligne_champ("taux_acces", entrees, sources, avec_definition=definir)
    if not definir:
        return ligne
    ancienne = _definition_courte(f.champs.get("taux_acces", {})).rstrip(".")
    recente = next((v for _, v in entrees if v["statut"] == "disponible" and v.get("valeur") is not None), None)
    phrase = {"psup": TAUX_ACCES_PSUP, "mm": TAUX_ACCES_MASTER}.get(espace)
    if not ancienne or f". Définition : {ancienne}" not in ligne:
        return ligne
    if recente is None or phrase is None:
        return ligne.replace(f". Définition : {ancienne}", "", 1)        # rien à expliquer sans valeur
    return ligne.replace(f". Définition : {ancienne}",
                         ". Définition : " + phrase.replace("N %", f._valeur_lisible(recente)).rstrip("."), 1)


SABOTAGES = ("lp_avec_licences", "source_site_pour_sise", "alternance_sise_exclue",   # licence pro à part (17/11)
             # Relecture d'affichage V3b (18/11), points 2 à 5 et 7.
             "national_taux_seul", "homonyme_avant", "lien_places_sans_reserve", "session_sans_millesime",
             "tiret_long_garde", "etablissement_taux_seul",
             # M1 (ordre 2026-12-03-1124, src/v2/insertion_m1.py) : la ligne d'avant (trois parts) revient ; la phrase
             # d'apprentissage disparaît de lire_fiche. Côté site : `fiches_phrase_recomposee` (src/api/fiches.py).
             "insertion_m1_avant", "apprentissage_m1_absent", "national_m1_avant",
             "bts_toutes_options",   # lot 3 M1 (ordre 2026-12-10-1750) : B858 éteint, une fiche à option lit toutes les options
             "bts_series_numerotees",   # B860 (ordre 2026-12-10-2040) : les deux séries nommées redeviennent numérotées
             "lp_trouvees_par_licence", "vide_avant_site", "lp_texte_non_lu", "insertion_sans_raison",
             "poursuites_sans_attribution",   # vague 2 : poursuites Onisep rendues sans attribution (src/v2/poursuites.py)
             "essentiel_tout", "definitions_supprimees", "intitule_sous_chaine", "ex_aequo_coupes", "libelles_absents",
             "appel_entier_refuse", "zone_ignoree", "portee_insertion_absente", "effectifs_juxtaposes",
             "compte_candidats_rendu", "cs_intitule_prefiltre", "fiche_sans_nature", "cs_non_filtrable", "cs_voisin_tu",
             "cs_trouver_ignore", "prefiltre_plafonne", "types_figes", "cs_voisin_apres", "prepa_metiers",
             "prepa_cupge_type_stocke", "prepa_mentions_ignorees",
             # Lot PASS/LAS (src/v2/sante.py, LEVIERS) : leviers des sorties d'outils (CRITERE-pass-las.md, section 3).
             "sante_metiers", "sante_filiere_en_trop", "sante_sans_pour_qui", "sante_sans_regles",
             "sante_deux_ans_redoublement", "sante_national_altere", "sante_acces_ignore",
             # Correctifs de l'éclaireur (RAPPORT.md du 10/10, D-1 à D-3).
             "sante_valeurs_partielles", "sante_kine_sans_exception", "sante_kine_sans_condition",
             "sante_regles_connaissance_absentes", "sante_kine_jointe_partout",
             "sante_places_voie_seule", "sante_las_somme_seule", "cs_par_lien_seul", "lieu_compose", "sante_parts_sans_ecart", "non_selective_sans_definition", "sante_point6_pass_seul", "sante_phrases_avant",
             # V3b couche 1, C3 (src/v2/ecoles.py) : écoles privées et concours communs.
             "jointure_ecole_eteinte", "bloc_melange", "bloc_sans_grade", "bloc_master_porte", "mot_reconnue",
             "echeance_affichee", "concours_ignores", "concours_ponctuation", "concours_sans_valeurs",
             "concours_sans_portee", "delivre_hors_titre", "meme_diplome_muet", "intitule_gabarit_vide", "prix_prive_cache", "renvoi_couche1_absent", "cout_voisin_garde", "cout_partage_garde", "cite_autre_annexe",
             "prix_double", "titres_cours_de_cursus",
             "places_parcoursup_confondues", "borne_cout_base", "prix_unite_apres", "insertion_double", "egalite_phrase_ignoree", "metiers_dans_filtre",
             # Fusion et contre-relecture du 19/11 (V3b) : emploi, R2, banques, portes, bornes.
             "devenir_arrondi_par_part", "devenir_non_declare", "titres_banque_propre", "places_toutes_portes",
             "borne_privees_muettes", "lignes_confondues", "prix_un_an_moyenne",
             "sante_arrondi_flottant",
             # B72 (ordre 2026-10-13-0836) : mots de discipline ignorés ; littéral non départagé avant l'enrichissement.
             "enrichissement_ignore", "litteral_apres",
             # B722 (ordre 2026-11-29-1625) : la liste par id, l'ordre d'avant, sans la ligne d'en-tête qui dit l'ordre.
             "ordre_par_id",
             # B75 (ordre 2026-10-13-1117) : la table des sigles tirée de la base est ignorée.
             "sigles_base_ignores",
             # B76 (ordre 2026-10-13-1117) : commune par son nom exact seulement, ni complément ni nom composé proposé.
             "commune_stricte",
             # B77 (ordre 2026-10-13-1117) : comparer sans le coût par défaut (l'ancien défaut).
             "comparer_sans_cout",
             # Lot vitesse, L2 (ordre 2026-10-26-1425) : le catalogue part tel que pydantic le produit.
             "catalogue_non_compacte",
             # Train P1 (ordre 2026-10-27-1915, B180) : l'ouverture ne compare plus les domaines de la base à DomaineCle.
             "domaines_figes",
             # B195 : la requête par fiche sur rangement_lu d'avant la table lue à l'ouverture (mesure avant/après).
             "rangements_par_requete",
             # Train P2 (B260) : la note « on n'entre pas en pharmacie après le bac » malgré un filtre de types sans PASS ni LAS.
             "note_sante_sur_types",
             # Train P2 (B240) : la recherche par commune sans les fiches du même établissement hors de la commune.
             "ailleurs_ignore",
             # Train P2 (B241) : recherche et lecture sans les bornes de l'ensemble.
             "bornes_ignorees",
             # Train P2 (B220) : aucune chaîne de procédure du lot L4.
             "chaines_l4_ignorees",
             # Train P2 (B232) : la sortie de metiers d'une licence liste chaque master compatible et ses métiers.
             "metiers_non_regroupes",
             # Lot Dauphine (B322) : poursuites du site rendues sans l'ordre des années ; alias de recherche du site ignoré.
             "ordre_perdu", "alias_site_ignore",
             # F1 (B329) : fiches du site listées malgré un filtre sur un chiffre qu'elles ne publient pas.
             "univ_classee_sans_valeur",
             # Recette v2t, R1 : capacité du site hors de l'essentiel ; metiers d'une fiche du site sans ses métiers cités.
             "capacite_site_hors_essentiel", "metiers_site_ignores",
             # D-R1-2 : filtre de type sans les fiches qui disent le grade ; ou élargi à toute fiche « autre ».
             "grade_ignore", "grade_elargi",
             # Relecture de la prod (ordre 2026-11-17-2011) : un levier par mécanisme, voir la docstring du module.
             "suites_sans_onisep", "mention_master_exacte", "comparer_cout_sans_objet", "alternance_critere_tu",
             "ligne_sans_type", "departement_none", "master_formation_minimale", "chaines_hors_cible",
             "las_compte_national", "sante_ligatures_perdues", "intitule_exact_apres", "duree_repartition",
             "dauphine_avant", "jargon_moteur_avant",
             # Contre-relecture de la PR A (18/11), retouches R1 à R10.
             "homonyme_par_liste", "alternance_phrase_pr_a", "las_a_mi_chemin", "comparer_a_mi_chemin",
             "commune_du_texte_ignoree", "cout_borne_scolarite_seule", "pluriel_sur_un", "dauphine_r7_avant",
             "type_du_texte_apres_commune",
             # B733 (29/11) : regroupement et ligne de liste sans les noms Parcoursup (comportement d'avant).
             "homonyme_sans_parcoursup",
             # B725 (30/11) : les prix des lignes des blocs d'école ne sont pas déclarés au vérificateur.
             "prix_blocs_non_declares",
             # B704 (30/11) : la borne de coût tait les formations publiques sans coût renseigné.
             "publiques_muettes", "ecoles_comptees_deux_fois",
             # B724 (30/11) : le prix de la 1re année sans la suite que la fiche publie.
             "prix_1re_annee_seule",
             # B763 (30/11) : trouver_formation sans les mots du nom Parcoursup (recherche d'avant).
             "nom_parcoursup_non_lu",
             # B765 (ordre 2026-11-30-2035) : les lignes du document comptées par (page, n), comme avant.
             "ligne_par_page",
             # B711 (même ordre) : l'en-tête de lire_fiche garde le statut du lieu quand une autre école délivre.
             "statut_du_lieu_garde",
             # B490/B577 (même ordre) : les parts sans la ligne du petit effectif.
             "parts_sans_effectif",
             # B784 (ordre 2026-12-01-0950) : 0 admis en 2025, parts de 2023 et 2024 sans la ligne qui dit leur effectif inconnu.
             "parts_anciennes_sans_effectif_muettes",
             # B496/B543 (même ordre) : deux lignes InserJeunes de même libellé, sans la ligne qui le dit.
             "insertion_deux_lignes_muette",
             # Taux d'accès (même ordre) : la définition « en clair » de la base, commune à Parcoursup et aux masters.
             "taux_acces_definition_avant",
             # Lot rendu vérité 2 (ordre 2026-11-30-2105) : B772, la réserve d'absence ; B780, la définition de la sélective
             "absence_sans_reserve", "selective_sans_definition",
             # Lot rendu vérité 3 (ordre 2026-12-01-0010) : B795, la page officielle pas encore reprise
             "page_non_reprise_avant",
             # Phrases d'attente (ordre 2026-12-02-1030, B810, src/v2/phrases.py) : un outil de plus au catalogue, sans
             # phrase ; une phrase qui reprend un argument écrit par le modèle ; et les deux leviers déménagés de
             # pipeline.py avec la logique qu'ils sabotent (B57 et B654).
             "catalogue_outil_sans_phrase", "phrase_avec_argument", "etiquette_compte", "concours_non_compte")


def _ligne_ordre(o: dict, tronque: bool) -> str:
    """B722 (Matteo 16077) : la ligne d'en-tête qui dit l'ordre de la liste, pour que le modèle ne lise ni un classement
    de qualité ni, quand la liste est coupée, une liste complète, et qu'il affine avec l'élève. Aucune règle de prompt."""
    t = (f"Ordre de la liste : du plus grand nombre de places (session {o['session']}) au plus petit ; ce n'est pas un "
         "classement de qualité ni un choix fait pour l'élève")
    if o["sans_chiffre"]:
        nouv = f", dont {o['nouvelles_2026']} nouvelle(s) au catalogue 2026" if o["nouvelles_2026"] else ""
        t += f" ; {o['sans_chiffre']} formation(s) sans chiffre de places{nouv}, rangée(s) à la fin"
    if tronque:
        t += (" ; liste incomplète : pour trouver celles qui lui correspondent, affiner avec l'élève (ville, type de "
              "formation, spécialité, alternance)")
    return t + "."


# R2 (contre-relecture de la PR A, 18/11) : la définition unique de la ligne « Existe en alternance » d'une fiche
# Parcoursup, que la valeur soit disponible ou non (`Outils._ligne_alternance`).
DEFINITION_ALTERNANCE_PSUP = ("Pour une formation Parcoursup : une entrée en apprentissage en 1re année du même diplôme, "
                              "rattachée à cette formation par son établissement ou par sa commune dans les données "
                              "Parcoursup de l'apprentissage ; leur absence ne prouve pas qu'aucune alternance n'existe")
# trouver_formation (lot C, C4 = a, Matteo 10846) : 10 candidats, ou tout le groupe à égalité au meilleur score s'il en
# compte au plus 25. Mesure du 26/09 (docs/cerveau/lotC/mesures/depart_lotC.json, ex_aequo) : sur 81 appels non vides
# des étapes 3 et 4, les groupes au score 1,0 de plus de 10 font 11, 12, 13, 13 et 23 candidats (13 PASS de Lille,
# dont psup:36433 à 6 %, coupé), plus une demande nationale à 179 ; 25 est un choix, pas une mesure.
CANDIDATS = 10
GROUPE_MAX = 25
# Résultat vide (CONTRAT-etape4, section 7, T3). Mesure du 26/09 : 7 BUT en apprentissage dans toute la base, sur 131 BUT
# (V-INF-09 : « aucun BUT en apprentissage [...] tous domaines confondus », faux en réalité).
PERIMETRE_VIDE = ("0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail l'informatique, le "
                  "numérique, la santé et les maths, et l'apprentissage seulement en partie. Élargis ou reformule la "
                  "recherche ; sinon dis « je n'en trouve pas dans ma base », jamais « il n'en existe pas ».")

TypeFormation = Literal["pass", "las", "licence", "but", "bts", "cpge", "cupge", "ifsi", "diplome_sante",
                        "ecole_ingenieur", "titre_pro"]
# B26 (go de Matteo 11929) : la v2i filtre aussi les certificats de spécialisation, type calculé de la base
# (bc.TYPES_CALCULES). Les versions antérieures gardent leur énumération, donc leur catalogue à l'octet.
TypeFormationCs = Literal["pass", "las", "licence", "but", "bts", "cpge", "cupge", "ifsi", "diplome_sante",
                          "ecole_ingenieur", "titre_pro", "cs"]
DESCRIPTION_TYPES_CS = "« licence » inclut les LAS ; « cs » : certificats de spécialisation (CS)"
# Lot 1 éco-gestion (v2n seulement, comme « cs » pour la v2i) : le type calculé « dcg ». Les versions antérieures gardent
# leur énumération et leur catalogue à l'octet (test_catalogue_v2g_inchange_et_v2h_ajoute_metiers_a_la_fin).
TypeFormationEco = Literal["pass", "las", "licence", "but", "bts", "cpge", "cupge", "ifsi", "diplome_sante",
                           "ecole_ingenieur", "titre_pro", "cs", "dcg"]
DESCRIPTION_TYPES_ECO = ("« licence » inclut les LAS ; « cs » : certificats de spécialisation (CS) ; « dcg » : diplôme de "
                         "comptabilité et de gestion (DCG)")
# Train P2 (v2s, ordre 2026-10-28-0840, B221) : les types stockés du lot L4 (table des types, T15 à T25), filtrables en
# v2s seulement ; les versions antérieures gardent leur énumération et leur catalogue à l'octet. Mesure du 28/10 sur la
# base L4 (canonique 92be44487f57) : 21 types stockés, dont 8 du lot (bpjeps 147, dejeps 3, deust 102, dn_made 329, dna
# 57, ecole_art 36, efts 450, iep 46). « fcil » et « dsp » y entrent avec P2 : retypage des fiches d'avant (Matteo 13712,
# section 6) et motif de T25 réparé (il portait un caractère de retour arrière au lieu de « \b », 28/10).
TYPES_P2 = ("efts", "deust", "dn_made", "dna", "ecole_art", "bpjeps", "dejeps", "iep", "fcil", "dsp")
TypeFormationL4 = Literal[(*get_args(TypeFormationEco), *TYPES_P2)]
DESCRIPTION_TYPES_L4 = (DESCRIPTION_TYPES_ECO + " ; « efts » : diplômes d'État du travail social (éducateur spécialisé, "
                        "assistant de service social, éducateur de jeunes enfants...) ; « deust » : DEUST ; « dn_made » : "
                        "DN MADE (métiers d'art et design) ; « dna » : diplôme national d'art ; « ecole_art » : autres "
                        "formations des écoles supérieures d'art ; « bpjeps », « dejeps » : brevet et diplôme d'État de la "
                        "jeunesse, de l'éducation populaire et du sport ; « iep » : instituts d'études politiques (Sciences Po) ; « fcil » : "
                        "formations complémentaires d'initiative locale ; « dsp » : diplômes de spécialisation professionnelle")
# Licence pro à part entière (Matteo 15610, décision de Jarvis du 17/11 ; docs/catalogue/CONCEPTION-licence-pro-moteur.md) :
# type calculé de la base (bc.TYPES_CALCULES), filtrable en v2w seulement (avec la mémoire) ; les versions antérieures
# gardent leur énumération et leur catalogue à l'octet. Une recherche « licence » ne rend jamais une licence pro.
TypeFormationLP = Literal[(*get_args(TypeFormationL4), "licence_pro")]
DESCRIPTION_TYPES_LP = (DESCRIPTION_TYPES_L4 + " ; « licence_pro » : licences professionnelles (jamais rendues par "
                        "« licence » ; les BUT ont leur type « but »)")
# Lot B (docs/forme/CONTRAT-forme-lotB.md, section 4.2) : libellés fixes, jamais un code brut à l'écran. Table fixe et
# non lue dans la base : le libellé le plus fréquent de `diplome_sante` est « DTS Imagerie médicale et radiologie
# thérapeutique » (36 sur 185, mesuré le 01/10), qui nommerait mal toute la catégorie (amendement v1.1 du contrat).
# Lu par l'étape « je cherche les ... » du pipeline ; un type filtrable sans libellé fait échouer l'ouverture (B29).
TYPES_PHRASE = {"pass": "PASS", "las": "LAS", "licence": "licences", "but": "BUT", "bts": "BTS",
                "cpge": "prépas (CPGE)", "cupge": "prépas universitaires", "ifsi": "IFSI",
                "diplome_sante": "diplômes paramédicaux", "ecole_ingenieur": "écoles d'ingénieurs",
                "titre_pro": "formations professionnelles (titres et certifications)", "cs": "certificats de spécialisation",
                "dcg": "DCG",
                "efts": "diplômes du travail social", "deust": "DEUST", "dn_made": "DN MADE",
                "dna": "diplômes nationaux d'art (DNA)", "ecole_art": "écoles supérieures d'art", "bpjeps": "BPJEPS",
                "dejeps": "DEJEPS", "iep": "IEP (Sciences Po)", "fcil": "FCIL", "dsp": "DSP",
                "licence_pro": "licences professionnelles"}
# M6d (relecture de la prod) : « titres professionnels » nommait un type qui en compte 274 sur 647 ; le reste sont des
# certifications d'écoles et 4 DEUST (mesure du 17/11, relecture-prod/M6.md). Le libellé ne dit plus « titre
# professionnel ». « inscrits au RNCP », proposé par le rapport, n'est pas repris : non mesuré fiche par fiche.
# B29, lot ménage (go de Matteo 11950) : types de la base que le filtre `types` n'admet pas, chacun avec sa raison. Les
# énumérations restent déclarées (le catalogue du modèle ne bouge pas à l'octet) ; c'est l'ouverture qui vérifie
# qu'elles suivent la base (verifier_types). Mesure du 09/10 sur 943d7a1d9d2d : 13 types stockés = 11 filtrables + ces 2.
EXCLUS_DU_FILTRE = {"master": "servi par chercher_masters",
                    "autre": "fiches sans type ; les CS en sont tirés par le type calculé « cs »",
                    "dcg": "type calculé du lot 1 éco-gestion, filtrable en v2n seulement (TypeFormationEco)",
                    "licence_pro": "type calculé (licence pro à part entière), filtrable en v2w seulement (TypeFormationLP)"}


def verifier_types(types_base, l4: bool = False) -> None:
    """Refuse l'ouverture si un type de la base n'est ni filtrable ni exclu nommément, ou si un type filtrable n'a pas
    de libellé. Mesure du 08/10 (MESURE-b24-b29) : les listes tapées supposaient un ensemble de types que rien ne
    gardait, et `lister_valeurs` annonçait déjà deux types que le filtre refuse. Levier `types_figes`. `l4` (v2s, B221) :
    les types du lot L4 sont filtrables."""
    if sabotage() == "types_figes":
        return
    filtrables = set(get_args(TypeFormationL4 if l4 else TypeFormationCs))
    sans_filtre = sorted(set(types_base) - filtrables - set(EXCLUS_DU_FILTRE))
    if sans_filtre:
        raise ValueError(f"types de la base ni filtrables ni exclus nommément ({sans_filtre}) : les ajouter à "
                         "TypeFormation avec leur libellé dans TYPES_PHRASE, ou à EXCLUS_DU_FILTRE avec leur raison")
    sans_libelle = sorted(filtrables - set(TYPES_PHRASE))
    if sans_libelle:
        raise ValueError(f"types filtrables sans libellé ({sans_libelle}) : ajouter leur libellé à TYPES_PHRASE")
# B26, M3 : mots d'une filière de CS qui n'ont pas à figurer dans le texte cherché pour qu'elle soit nommée (mesure du
# 08/10, mesures/etat_autre.py : 5 appels archivés typés nomment ainsi la filière d'un CS).
MOTS_VIDES_FILIERE = frozenset({"aux", "de", "la", "le", "et"})


def notion(cle: str) -> str:
    return cle.split("@", 1)[0]


# B572 : la règle de titre vit dans rendu_v3b (un seul endroit pour les outils, la désignation et les cartes du site).
from src.v2.rendu_v3b import GABARIT_VIDE, intitule_lisible  # noqa: E402,F401


# B572, Q2 (a) arbitrée par Jarvis le 24/11 : le coût que la base porte déjà, montré dans la vue courte d'une fiche privée.
# Relectures R2 et R3 du 24/11 : « Gratuit en apprentissage : oui » perdait la restriction de la source (« en 2e et 3e
# année », ISEN Toulon) ; la gratuité reste dans le texte de la source, seul porteur de sa nuance, et hors de la vue courte.
PRIX_COURT = ("cout.scolarite_total_eur", "cout.scolarite_annuel_eur", "cout.texte_source")
RAISON_COUT_VOISIN = ("l'Onisep ne publie pas de coût pour cette formation à ce lieu ; le coût qu'il publie pour les autres "
                      "formations de ce type au même lieu n'est pas le sien")


RAISON_COUT_PARTAGE = ("l'Onisep publie un seul coût pour plusieurs formations de ce lieu que mes sources ne savent pas "
                       "distinguer ; on ne sait pas à laquelle il s'applique")


def sans_cout_voisin(fiche: dict, indiscernables: set[str] = frozenset()) -> dict:
    """Relecture R3 du 24/11 (ordre 2026-11-24-0720), bloquant : un coût rattaché par la règle « même famille »
    (`src/collect/couts.py`, règle 3) est celui d'AUTRES formations du même lieu ; la règle ne joue que si aucune ligne
    Onisep ne porte l'intitulé de la fiche. Mesure du 24/11 sur la base servie : 80 fiches privées (62 chiffrées, 18 en
    fourchette), dont psup:31372 (CPGE ECG de Stanislas, prix de la PSI*) et psup:16090 (BTSA Gestion et protection de la
    nature, prix de « métiers du végétal »), rendues comme le prix de la fiche en vue détaillée, déjà en prod. Le coût
    devient non disponible, avec sa raison ; la règle de la base reste à reprendre au train (backlog). Levier
    `cout_voisin_garde`.

    B699 (go de Jarvis du 24/11, contre-relecture R3) : même traitement pour une fiche dont la ligne Onisep est partagée
    avec des fiches que rien ne distingue (`couts_indiscernables`) ; psup:30821 (ISEN Marseille) servait le prix de Toulon
    en vue détaillée et dans comparer. Levier `cout_partage_garde`."""
    v = fiche["valeurs"]
    disponible = any(notion(k).startswith("cout") and x.get("statut") == "disponible" for k, x in v.items())
    voisin = sabotage() != "cout_voisin_garde" and any(
        notion(k).startswith("cout") and x.get("rattachement") == "onisep_uai_famille" and x.get("statut") == "disponible"
        for k, x in v.items())
    partage = (sabotage() != "cout_partage_garde" and disponible
               and (fiche.get("formation") or {}).get("id") in indiscernables)
    if not (voisin or partage):
        return fiche
    raison = RAISON_COUT_VOISIN if voisin else RAISON_COUT_PARTAGE
    garde = {k: x for k, x in v.items() if not notion(k).startswith("cout.")}
    for k, x in v.items():
        if notion(k) == "cout":
            garde[k] = {**x, "statut": "non_disponible", "valeur": None, "raison": raison}
    return {**fiche, "valeurs": garde}


def couts_indiscernables(con) -> set[str]:
    """Relecture R3 du 24/11 (Q2-06) : fiches dont la ligne Onisep du coût est aussi celle d'autres fiches que rien ne
    distingue (même intitulé, même spécialité). Mesure du 24/11 sur la base servie : psup:30821 (ISEN, bachelor
    informatique, jeux vidéo et réalité virtuelle, Marseille 11e, page publique de psup:39031) porte le prix du bachelor
    cybersécurité de Toulon (AF.134378), seule ligne Onisep de l'UAI, que les deux fiches « Formation Bac + 3 » se
    partagent ; 4 lignes ainsi partagées, 19 fiches de la vue courte (26 dans toute la base). Le coût peut être juste pour
    l'une d'elles, sans qu'on sache laquelle."""
    par_af: dict[str, set] = {}
    for i, ident in con.execute("SELECT id, identifiant_source FROM valeur WHERE champ IN ('cout.scolarite_total_eur', "
                                "'cout.scolarite_annuel_eur') AND statut = 'disponible' AND rattachement = 'onisep_uai_intitule'"):
        par_af.setdefault(ident, set()).add(i)
    ids = sorted({i for v in par_af.values() if len(v) > 1 for i in v})
    cles = {}
    for k in range(0, len(ids), 500):
        lot = ids[k:k + 500]
        cles.update({r[0]: (r[1], r[2]) for r in con.execute(
            f"SELECT id, intitule, specialite FROM formation WHERE id IN ({','.join('?' * len(lot))})", lot)})
    return {i for v in par_af.values() if len(v) > 1 and len({cles.get(x) for x in v}) == 1 for i in v}


def prix_prive_court(form: dict, tout: dict, indiscernables: set[str] = frozenset()) -> set[str]:
    """B572 (ordre 2026-11-24-0720) : une fiche privée dont la base porte un coût chiffré (Onisep, `src/collect/couts.py`)
    le montre dans `lire_fiche` sans `detail` ; avant, seul son nom sortait dans « autres chiffres » (contre-relecture du
    19/11, N-04 : ISEN Toulon, 7 500 euros en base, « ni prix »). Mesure du 24/11 sur la base servie : 1 128 fiches privées
    sans couche 1 avec un coût chiffré ; source Onisep Idéo-Actions, relue sur 30 fiches le 23/09 (30 conformes,
    results/donnee_etape_b/relecture_30_couts.md), extension aux 17 domaines non relue : 20 fiches à la relecture
    indépendante du lot. Une fiche d'école de la couche 1 garde son seul prix (R1, `ecoles.prix_ecole`, retiré avant).
    Levier `prix_prive_cache`."""
    if sabotage() == "prix_prive_cache" or not str(form.get("statut") or "").startswith("Priv"):
        return set()
    if form.get("id") in indiscernables and sabotage() != "cout_partage_garde":
        return set()
    if not any(notion(k) in ("cout.scolarite_total_eur", "cout.scolarite_annuel_eur") and v.get("statut") == "disponible"
               and v.get("rattachement") == "onisep_uai_intitule" for k, v in tout.items()):
        return set()
    return {n for n in PRIX_COURT if any(notion(k) == n and v.get("statut") == "disponible" for k, v in tout.items())}


def _essentiel() -> frozenset:
    return ESSENTIEL - {"site_capacite"} if sabotage() == "capacite_site_hors_essentiel" else ESSENTIEL


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


# ── Schémas des outils ─────────────────────────────────────────────────────────────────────
class _Outil(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PresDe(_Outil):
    commune: str = Field(max_length=80, description="nom de la commune (ou son code INSEE) ; inutile d'appeler "
                                                    "trouver_commune avant")
    departement: str | None = Field(None, max_length=3, description="code du département, pour une commune homonyme")
    rayon_km: float = Field(gt=0, le=300)


class Tri(_Outil):
    champ: str = Field(description="taux_acces, places, candidats_ont_postule, distance... (liste dans l'erreur)")
    sens: Literal["asc", "desc"] = "desc"


CS_INTITULE = "Certificat de Spécialisation"
CS_REGLE = "certificat de spécialisation nommé : sa filière exacte et l'intitulé « Certificat de Spécialisation »"


class ChercherFormations(_Outil):
    """Formations post-bac (Parcoursup et apprentissage) qui passent TOUS les filtres. Plusieurs types et plusieurs
    filières se combinent dans un seul appel. Rend le nombre total, si la liste est tronquée, et combien de formations
    sont écartées faute de valeur."""
    types: list[TypeFormation] | None = Field(None, description="« licence » inclut les LAS")
    filieres: list[str] | None = Field(None, description="noms de filière, ex. « Informatique », « Services "
                                       "informatiques aux organisations » ; un nom inconnu renvoie les noms proches, "
                                       "inutile d'appeler lister_valeurs avant")
    intitule_contient: str | None = Field(None, max_length=80)
    apprentissage: bool | None = None
    statut: Literal["public", "prive"] | None = None
    communes: list[str] | None = Field(None, max_length=20, description="noms de communes (ou codes INSEE)")
    departements: list[str] | None = Field(None, max_length=20, description="codes de département, ex. 63")
    regions: list[str] | None = Field(None, max_length=18)
    pres_de: PresDe | None = None
    taux_acces_min: float | None = Field(None, ge=0, le=100, description="taux d'accès >= cette valeur")
    taux_acces_max: float | None = Field(None, ge=0, le=100, description="taux d'accès < cette valeur")
    places_min: float | None = Field(None, ge=0)
    part_bac_techno_min: float | None = Field(None, ge=0, le=100, description="part des admis néo-bacheliers techno >=")
    part_bac_pro_min: float | None = Field(None, ge=0, le=100, description="part des admis néo-bacheliers pro >=")
    session: Literal["2023", "2024", "2025"] = "2025"
    tri: Tri | None = None
    limite: int = Field(20, ge=1, le=50)


class ChercherMasters(_Outil):
    """Masters MonMaster (informatique et maths) qui passent tous les filtres."""
    mention_contient: str | None = Field(None, max_length=80)
    secteurs: list[str] | None = None
    regions_academiques: list[str] | None = None
    departements: list[str] | None = Field(None, max_length=20)
    pres_de: PresDe | None = None
    alternance: bool | None = None
    capacite_min: float | None = Field(None, ge=0)
    tri: Tri | None = None
    limite: int = Field(20, ge=1, le=50)


class TrouverCommune(_Outil):
    """Résout un nom de commune ; plusieurs homonymes = plusieurs candidats."""
    nom: str = Field(min_length=1, max_length=80)
    departement: str | None = Field(None, max_length=3)


class ListerValeurs(_Outil):
    """Valeurs exactes admises par un filtre, avec le nombre de formations."""
    champ: Literal["type", "filiere", "region", "departement", "region_academique", "secteur_master"]
    types: list[TypeFormation] | None = None


class LireFiche(_Outil):
    """Chiffres d'une ou plusieurs formations (jusqu'à 5 en un seul appel avec « ids »), chacun avec sa source, son
    année et la raison d'un « non disponible ». Par défaut l'essentiel (taux d'accès, places, répartition des admis par
    bac, candidats, insertion) ; detail=true pour tout."""
    id: str | None = Field(None, max_length=40, description="identifiant d'une fiche, ex. psup:7596")
    ids: list[str] | None = Field(None, min_length=1, max_length=5, description="jusqu'à 5 fiches lues ensemble")
    detail: bool = False


class TrouverFormation(_Outil):
    """Retrouve une formation NOMMÉE par l'élève (« le BUT info de Lens », « MP2I à Clemenceau », « l'IUT Lyon 1 »).
    Rend les 10 candidats les plus proches (tous ceux à égalité au meilleur score, jusqu'à 25) avec leur identifiant,
    à lire ensuite avec lire_fiche."""
    texte: str = Field(min_length=2, max_length=200)
    commune: str | None = Field(None, max_length=80)
    types: list[TypeFormation] | None = Field(None, max_length=11)


class Comparer(_Outil):
    """2 à 5 formations côte à côte : mêmes chiffres, mêmes années, chacun sourcé."""
    ids: list[str] = Field(min_length=2, max_length=5)
    champs: list[str] | None = Field(None, max_length=15, description="notions à comparer ; défaut : l'essentiel")


ThemeProcedure = Literal["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9"]


class ChercherConnaissance(_Outil):
    """Procédures officielles : calendrier et règles de Parcoursup et de MonMaster, admission, accès aux études de santé
    et formations paramédicales, diplômes, cursus et concours, réorientation, bourses et aides, césure, handicap,
    apprentissage, mobilité. Rend jusqu'à 4 extraits de pages officielles, chacun avec sa référence [[id]], sa source,
    sa date de relevé et son statut (en vigueur ou annoncé), ou « aucune section » si le corpus ne couvre pas la question."""
    question: str = Field(min_length=3, max_length=300)
    theme: ThemeProcedure | None = Field(None, description="optionnel : T1 Parcoursup ; T2 MonMaster ; T3 admission ; "
                                         "T4 santé et paramédical ; T5 diplômes, cursus, concours ; T6 réorientation ; "
                                         "T7 bourses et aides ; T8 césure ; T9 handicap, apprentissage, mobilité")


# Lot v2 (v2j seulement) : le thème T0, la fiche « Comment je fonctionne » de Claire (Matteo 12275, routeur 3). Les
# catalogues des versions antérieures restent identiques à l'octet (tests de catalogue).
ThemeProcedureV2j = Literal["T0", "T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9"]


class ChercherConnaissanceV2j(ChercherConnaissance):
    """Procédures officielles : calendrier et règles de Parcoursup et de MonMaster, admission, accès aux études de santé
    et formations paramédicales, diplômes, cursus et concours, réorientation, bourses et aides, césure, handicap,
    apprentissage, mobilité ; et Claire elle-même : qui elle est, d'où viennent ses chiffres, ce qu'elle retient et ce
    que garde le navigateur, ses limites (thème T0). Rend jusqu'à 4 extraits, chacun avec sa référence [[id]], sa source,
    sa date de relevé et son statut (en vigueur ou annoncé), ou « aucune section » si le corpus ne couvre pas la question."""
    theme: ThemeProcedureV2j | None = Field(None, description="optionnel : T0 Claire et Clairière (fonctionnement, "
                                            "données, sources) ; T1 Parcoursup ; T2 MonMaster ; T3 admission ; "
                                            "T4 santé et paramédical ; T5 diplômes, cursus, concours ; T6 réorientation ; "
                                            "T7 bourses et aides ; T8 césure ; T9 handicap, apprentissage, mobilité")


SCHEMAS_LOT_V2: dict[str, type[BaseModel]] = {"chercher_connaissance": ChercherConnaissanceV2j}


# ── Fil des maths, marche F2 (version v2g seulement) ───────────────────────────────────────
# Ordre 2026-10-04-1548, choix A de Matteo (outil « suites », 04/10). Clés : les 12 domaines principaux de la vue
# rangement_lu, extraites de la base a49826ee3c9f par script le 04/10 (SELECT DISTINCT cle ... role = 'principal').
# Train P1 (B180, ordre 2026-10-27-1915) : les clés sont lues dans `perimetre.json` (formes de phrase des libellés
# d'affichage relus), plus tapées ici. Mesure du 27/10 sur la base L3 (d85f7f1d4d0c) : 17 clés principales dans
# rangement_lu, égales aux 17 formes de phrase. L'ouverture refuse une base dont un domaine principal manque ici
# (`activer_fil`) : un domaine que le modèle ne peut pas demander serait invisible au filtre.
from src.v2.perimetre import REGLES as _REGLES_PERIMETRE  # noqa: E402

DomaineCle = Literal[tuple(sorted(_REGLES_PERIMETRE["phrase"]))]
DESCRIPTION_DOMAINES = ("domaines PRINCIPAUX de la formation, ex. « maths » ; le résultat donne aussi le nombre de "
                        "formations par type")


class ChercherFormationsFil(ChercherFormations):
    """Formations post-bac (Parcoursup et apprentissage) qui passent TOUS les filtres. Plusieurs types, plusieurs
    filières et plusieurs domaines se combinent dans un seul appel. Rend le nombre total, si la liste est tronquée, et
    combien de formations sont écartées faute de valeur."""
    domaines: list[DomaineCle] | None = Field(None, description=DESCRIPTION_DOMAINES)


class ChercherMastersFil(ChercherMasters):
    """Masters MonMaster (informatique et maths) qui passent tous les filtres."""
    domaines: list[DomaineCle] | None = Field(None, description=DESCRIPTION_DOMAINES)


class Suites(_Outil):
    """Suites officielles d'une licence : les mentions de master que le ministère juge compatibles avec sa mention
    (liste officielle 2026), et combien de masters de la base portent chacune. Donne une mention de licence
    (« Mathématiques ») OU l'identifiant d'une fiche de licence. Ce n'est pas un relevé de ce que font les diplômés."""
    mention: str | None = Field(None, max_length=120, description="mention de licence, ex. « Mathématiques »")
    id: str | None = Field(None, max_length=40, description="identifiant d'une fiche de licence, ex. psup:7596")


# Libellé validé par Matteo (F0-3, 11355 ; contrat débouchés 9.4 v1.5).
LIBELLE_SUITE = ("La licence {licence} fait partie des licences que le ministère juge compatibles avec le master "
                 "{master} (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés.")
SCHEMAS_FIL: dict[str, type[BaseModel]] = {"chercher_formations": ChercherFormationsFil,
                                           "chercher_masters": ChercherMastersFil, "suites": Suites}


class Metiers(_Outil):
    """Métiers accessibles avec un diplôme, selon l'Onisep (il cite le diplôme comme formation minimale pour exercer le
    métier), et le chemin inverse, d'un métier vers les diplômes et les étapes (concours) qui y mènent. Donne UNE
    entrée : l'identifiant d'une fiche, OU une mention avec son niveau (« master Actuariat »), OU un métier
    (« actuaire »). Ce n'est pas un relevé de ce que font les diplômés, et il n'y a aucun salaire."""
    id: str | None = Field(None, max_length=40, description="identifiant d'une fiche, ex. psup:10204")
    mention: str | None = Field(None, max_length=140, description="niveau et mention, ex. « master Actuariat »")
    metier: str | None = Field(None, max_length=120, description="nom de métier, ex. « actuaire »")


# Version v2h (contrat Métiers v0.2, section 6) : l'outil n'est dans le catalogue que des versions qui le déclarent.
SCHEMAS_METIERS: dict[str, type[BaseModel]] = {"metiers": Metiers}


class MetiersV06(Metiers):
    """Conditions d'accès aux métiers, lues dans des données officielles (Onisep, ministères) : d'un diplôme vers les
    métiers dont il est la formation minimale requise selon l'Onisep (pour une licence, aussi par les masters
    compatibles), ou d'un métier vers ses formations minimales, ses étapes (concours, master M2E, doctorat) et son niveau
    d'accès. Chaque fait porte un identifiant à citer entre doubles crochets. Ce n'est pas un relevé du devenir des
    diplômés. Donne UNE entrée : l'identifiant d'une fiche, OU une mention avec son niveau (« master Actuariat »), OU un
    métier (« actuaire »)."""
    model_config = {**Metiers.model_config, "title": "Metiers"}     # même nom d'outil vu par le modèle que la v2h


# Version v2i (contrat Métiers v0.6, 1.2, texte validé par Matteo 11645) : même paramètres, description neuve.
SCHEMAS_METIERS_V06: dict[str, type[BaseModel]] = {"metiers": MetiersV06}


# B26 (go de Matteo 11929) : le type « cs » dans les trois outils qui filtrent par type, v2i seulement. Même titre et
# même description que les schémas qu'ils remplacent : le catalogue ne change que par la valeur « cs » et sa définition.
class ChercherFormationsCs(ChercherFormationsFil):
    __doc__ = ChercherFormationsFil.__doc__
    model_config = {**ChercherFormationsFil.model_config, "title": "ChercherFormationsFil"}
    types: list[TypeFormationCs] | None = Field(None, description=DESCRIPTION_TYPES_CS)


class TrouverFormationCs(TrouverFormation):
    __doc__ = TrouverFormation.__doc__
    model_config = {**TrouverFormation.model_config, "title": "TrouverFormation"}
    types: list[TypeFormationCs] | None = Field(None, max_length=12, description=DESCRIPTION_TYPES_CS)


class ListerValeursCs(ListerValeurs):
    __doc__ = ListerValeurs.__doc__
    model_config = {**ListerValeurs.model_config, "title": "ListerValeurs"}
    types: list[TypeFormationCs] | None = Field(None, description=DESCRIPTION_TYPES_CS)


class SuitesCs(Suites):
    """Suites d'études officielles. D'une licence : les mentions de master que le ministère juge compatibles avec sa
    mention (liste officielle 2026), et combien de masters de la base portent chacune. D'une prépa (MPSI, MP2I, CUPGE) :
    la 2e année et sa présence dans le lycée, les concours de chaque 2e année et les écoles qui y recrutent, avec leurs
    sources ; une prépa ne mène directement à aucun métier. D'un PASS ou d'une LAS : pour qui (réforme de la rentrée
    2027), les filières de santé où la fiche permet de candidater, les règles (deux candidatures), les places publiées,
    les taux nationaux, la suite si l'on n'est pas admis, les diplômes au bout. Donne une mention (« Mathématiques »,
    « MPSI », « PASS », « LAS ») OU l'identifiant d'une fiche. Ce n'est pas un relevé de ce que font les diplômés."""
    model_config = {**Suites.model_config, "title": "Suites"}
    mention: str | None = Field(None, max_length=120, description="mention de licence, ex. « Mathématiques », voie "
                                "de prépa, ex. « MPSI », ou « PASS », « LAS »")
    concours: str | None = Field(None, max_length=80, description="prépa seulement : la banque de concours dont on veut "
                                 "les écoles, ex. « Mines-Ponts »")
    profil_sante: bool = Field(False, description="PASS ou LAS seulement : true si l'élève demande ses chances selon "
                               "son bac, sa mention ou son origine sociale (taux nationaux par profil)")


# Lot 1 éco-gestion (v2n) : le type « dcg » dans les trois outils qui filtrent par type, et une description des masters
# qui ne dit plus « informatique et maths ». Mêmes titres que les schémas qu'ils remplacent.
class ChercherFormationsEco(ChercherFormationsCs):
    __doc__ = ChercherFormationsCs.__doc__
    model_config = {**ChercherFormationsCs.model_config, "title": "ChercherFormationsFil"}
    types: list[TypeFormationEco] | None = Field(None, description=DESCRIPTION_TYPES_ECO)


class TrouverFormationEco(TrouverFormationCs):
    __doc__ = TrouverFormationCs.__doc__
    model_config = {**TrouverFormationCs.model_config, "title": "TrouverFormation"}
    types: list[TypeFormationEco] | None = Field(None, max_length=13, description=DESCRIPTION_TYPES_ECO)


class ListerValeursEco(ListerValeursCs):
    __doc__ = ListerValeursCs.__doc__
    model_config = {**ListerValeursCs.model_config, "title": "ListerValeurs"}
    types: list[TypeFormationEco] | None = Field(None, description=DESCRIPTION_TYPES_ECO)


class ChercherMastersEco(ChercherMastersFil):
    """Masters MonMaster de la base qui passent tous les filtres."""
    model_config = {**ChercherMastersFil.model_config, "title": "ChercherMastersFil"}


SCHEMAS_ECO: dict[str, type[BaseModel]] = {"chercher_formations": ChercherFormationsEco,
                                           "trouver_formation": TrouverFormationEco, "lister_valeurs": ListerValeursEco,
                                           "chercher_masters": ChercherMastersEco}


# Train P2 (v2s, B221) : les types du lot L4 dans les trois outils qui filtrent par type. Mêmes titres que les schémas
# qu'ils remplacent.
class ChercherFormationsL4(ChercherFormationsEco):
    __doc__ = ChercherFormationsEco.__doc__
    model_config = {**ChercherFormationsEco.model_config, "title": "ChercherFormationsFil"}
    types: list[TypeFormationL4] | None = Field(None, description=DESCRIPTION_TYPES_L4)


class TrouverFormationL4(TrouverFormationEco):
    __doc__ = TrouverFormationEco.__doc__
    model_config = {**TrouverFormationEco.model_config, "title": "TrouverFormation"}
    types: list[TypeFormationL4] | None = Field(None, max_length=len(get_args(TypeFormationL4)),
                                                description=DESCRIPTION_TYPES_L4)


class ListerValeursL4(ListerValeursEco):
    __doc__ = ListerValeursEco.__doc__
    model_config = {**ListerValeursEco.model_config, "title": "ListerValeurs"}
    types: list[TypeFormationL4] | None = Field(None, description=DESCRIPTION_TYPES_L4)


# Train P2 (B232) : `famille` donne la liste complète d'une famille de métiers (grand domaine du ROME 4.0) d'une licence.
FamilleRome = Literal[tuple(sorted({*json.loads((Path(__file__).with_name("rome_familles.json")).read_text(
    encoding="utf-8"))["grands_domaines"], "autres"}))]


class MetiersL4(MetiersV06):
    __doc__ = MetiersV06.__doc__
    model_config = {**MetiersV06.model_config, "title": "Metiers"}
    famille: FamilleRome | None = Field(None, description="avec `mention` ou `id` d'une licence : la liste complète des "
                                                          "métiers de cette famille (code donné par la sortie)")


SCHEMAS_L4: dict[str, type[BaseModel]] = {"chercher_formations": ChercherFormationsL4,
                                          "trouver_formation": TrouverFormationL4, "lister_valeurs": ListerValeursL4}


class ChercherFormationsLP(ChercherFormationsL4):
    __doc__ = ChercherFormationsL4.__doc__
    model_config = {**ChercherFormationsL4.model_config}
    types: list[TypeFormationLP] | None = Field(None, description=DESCRIPTION_TYPES_LP)


class TrouverFormationLP(TrouverFormationL4):
    __doc__ = TrouverFormationL4.__doc__
    model_config = {**TrouverFormationL4.model_config}
    types: list[TypeFormationLP] | None = Field(None, max_length=len(get_args(TypeFormationLP)),
                                                description=DESCRIPTION_TYPES_LP)


class ListerValeursLP(ListerValeursL4):
    __doc__ = ListerValeursL4.__doc__
    model_config = {**ListerValeursL4.model_config}
    types: list[TypeFormationLP] | None = Field(None, description=DESCRIPTION_TYPES_LP)


class SuitesLP(SuitesCs):
    """Suites d'études. D'une licence : les mentions de master que le ministère juge compatibles avec sa mention (liste
    officielle 2026), et combien de masters de la base portent chacune. D'un autre diplôme (BTS, BUT, DEUST, titre
    professionnel...) : les poursuites d'études que l'Onisep cite après lui, au niveau national, sans garantie
    d'admission. D'une prépa (voies scientifiques, ECG, ECT, CUPGE) : la 2e année et sa présence dans le lycée, les
    concours de chaque 2e année et les écoles qui y recrutent, avec leurs places et leurs sources ; une prépa ne mène
    directement à aucun métier. D'un PASS ou d'une LAS : pour qui (réforme de la rentrée 2027), les filières de santé où
    la fiche permet de candidater, les règles (deux candidatures), les places publiées, les taux nationaux, la suite si
    l'on n'est pas admis, les diplômes au bout. Donne une mention (« Mathématiques », « MPSI », « PASS », « LAS ») OU
    l'identifiant d'une fiche. Ce n'est pas un relevé de ce que font les diplômés."""
    model_config = {**SuitesCs.model_config}
    # Lot A après prépa (ordre 2026-11-21-1235) : la doc ci-dessus et l'exemple de `concours` nomment les voies et les
    # banques de commerce ; seul ce schéma (v2w servie) change, les catalogues des versions d'avant restent à l'octet.
    concours: str | None = Field(None, max_length=80, description="prépa seulement : la banque de concours dont on veut "
                                 "les écoles, ex. « Mines-Ponts », « BCE »")


# M11 (relecture de la prod, contrat de `suites` étendu aux poursuites Onisep par Jarvis le 17/11) : la description de
# `suites` le dit en v2w seulement ; les versions antérieures gardent leur catalogue à l'octet.
SCHEMAS_LP: dict[str, type[BaseModel]] = {"chercher_formations": ChercherFormationsLP,
                                          "trouver_formation": TrouverFormationLP, "lister_valeurs": ListerValeursLP,
                                          "suites": SuitesLP}
SCHEMAS_METIERS_L4: dict[str, type[BaseModel]] = {"metiers": MetiersL4}
# Lot prépas (D2, Matteo 11993) : `suites` s'étend aux prépas en v2i seulement, les autres versions gardent leur schéma.
SCHEMAS_CS: dict[str, type[BaseModel]] = {"chercher_formations": ChercherFormationsCs,
                                          "trouver_formation": TrouverFormationCs, "lister_valeurs": ListerValeursCs,
                                          "suites": SuitesCs}
# B31 (lot prépas, décision de Jarvis du 09/10 : correction en base reportée à la prochaine base) : 9 prépas
# universitaires « CUPGE - » sont typées « autre » par la règle T10 (data/reference/types_etape_c.csv), qui ne lit que
# leur libellé détaillé ; leur catégorie Parcoursup est « CUPGE - Sciences, technologie, santé » comme les 14 autres.
# Mesure du 09/10 : `types: ["cupge"]` en rendait 14 sur 23. La règle vit ici, sous l'empreinte du cerveau.
CUPGE_PAR_INTITULE = {"cupge": "f.intitule LIKE 'CUPGE - %'"}
# M6c de la relecture de la prod (décision de Matteo 15720, 18/11) : le type « cs » rendait les fiches reliées à un
# diplôme CS (B26), et 442 fiches « Certificat de Spécialisation » sur 1 061 n'y étaient pas (base 0cf2d76283bc ; Albi :
# 0 rendue sur 4). L'intitulé que Parcoursup donne à ces fiches dit leur type ; il les fait entrer dans « cs » sans ligne
# de diplôme inventée. Mesure du 18/11 sur la même base : les 1 061 fiches portent l'une de ces deux formes, et aucune
# des 619 fiches déjà reliées n'en porte une autre. La règle vit ici, sous l'empreinte du cerveau (comme B31). Levier
# `cs_par_lien_seul` : le type d'avant.
CS_PAR_INTITULE = {"cs": "(f.intitule LIKE 'Certificat de Spécialisation - %' "
                         "OR f.intitule LIKE 'Certificat de Spécialisation Agricole - %')"}


# M16 de la relecture de la prod : un lieu dont le point est à plus de 30 km de sa commune (seuil choisi, pas mesuré) est
# marqué « a_verifier » à la construction de la base (base_etape_c.lieu_a_verifier) ; on n'écrit plus « Paris (1,1 km) »
# pour un point à Valence. Levier `lieu_compose` : la composition d'avant.
LIEU_A_VERIFIER = "lieu des cours à vérifier sur la fiche officielle"


_TIRETS_LONGS = re.compile("[\u2013\u2014]")


def sans_tiret_long(texte: str) -> str:
    """Point 7 de la relecture V3b : demi-cadratin et cadratin deviennent un tiret simple."""
    return _TIRETS_LONGS.sub("-", texte)


def lieu_a_verifier(lieux: list[dict] | None) -> bool:
    return bool(lieux) and lieux[0].get("precision_geo") == "a_verifier" and sabotage() != "lieu_compose"


def _cs_par_intitule() -> dict[str, str]:
    return {} if sabotage() == "cs_par_lien_seul" else CS_PAR_INTITULE
# Recette v2t, R1 du 30/10 (D-R1-2, Q2 ; go de Jarvis du 30/10) : « types=licence » = les formations qui confèrent le
# grade de licence. Les fiches typées « autre » qui le disent dans leur intitulé ou leur libellé de type entrent sous le
# filtre ; le critère se lit dans la donnée, jamais dans une liste d'ids. Mesure du 30/10 sur la base du gel : +27 (8 psup
# et 19 du site, toutes de Dauphine, publiques) ; aucun bachelor d'école ne dit « grade de licence » ; les IEP (23)
# restent sous leur type. Avant, la L1 MIDO (psup:25821) et les L2/L3 du site étaient écartées par types=['licence']
# (RAPPORT_R1.md, K-T1 à Q2). Pas de pendant « master » : ce type n'est pas admis par ces outils (les masters passent par
# chercher_masters, qui rend déjà les fiches du site, Q7 de R1).
GRADE_PAR_LIBELLE = {
    "licence": "(f.type = 'autre' AND (f.intitule LIKE '%grade de licence%' OR f.type_libelle LIKE '%grade de licence%'))",
}


def _grade_par_libelle() -> dict[str, str]:
    if sabotage() == "grade_ignore":
        return {}
    if sabotage() == "grade_elargi":                    # toute fiche « autre », dite ou non : le test doit rougir
        return {t: "(f.type = 'autre')" for t in GRADE_PAR_LIBELLE}
    return GRADE_PAR_LIBELLE


SCHEMAS: dict[str, type[BaseModel]] = {
    "chercher_formations": ChercherFormations, "chercher_masters": ChercherMasters,
    "trouver_formation": TrouverFormation, "lire_fiche": LireFiche, "comparer": Comparer,
    "trouver_commune": TrouverCommune, "lister_valeurs": ListerValeurs, "mettre_a_jour_profil": MettreAJourProfil,
}


# Étape 6 (CONTRAT-etape6, section 4) : l'outil n'est dans le catalogue que des versions qui le déclarent (v2e6), pour
# que les versions antérieures restent strictement identiques.
SCHEMAS_ETAPE6: dict[str, type[BaseModel]] = {"chercher_connaissance": ChercherConnaissance}
TOUS_SCHEMAS = {**SCHEMAS, **SCHEMAS_ETAPE6}


def _schema_compact(s: dict) -> dict:
    """Un schéma JSON sans le gabarit de pydantic : `title`, l'alternative `{"type": "null"}` et son `default` null d'un
    champ facultatif (absent de `required`, il l'est déjà), `additionalProperties` (pydantic refuse de toute façon un
    champ inconnu à l'exécution, `Outils.executer`). Descriptions, énumérations, bornes, défauts non nuls et champs
    requis sont gardés tels quels."""
    s = {k: v for k, v in s.items() if k != "title"}
    if "anyOf" in s:
        non_nuls = [x for x in s["anyOf"] if x != {"type": "null"}]
        if len(non_nuls) == 1 and len(non_nuls) < len(s["anyOf"]):
            reste = {k: v for k, v in s.items() if k not in ("anyOf", "default")}
            if s.get("default") is not None:
                reste["default"] = s["default"]
            s = {**non_nuls[0], **reste}
    for k in ("properties", "$defs"):
        if k in s:
            s[k] = {n: _schema_compact(v) for n, v in s[k].items()}
    if isinstance(s.get("items"), dict):
        s["items"] = _schema_compact(s["items"])
    if "anyOf" in s:
        s["anyOf"] = [_schema_compact(x) for x in s["anyOf"]]
    s.pop("additionalProperties", None)
    return s


def compacter(cat: list[dict]) -> list[dict]:
    """Lot vitesse, L2 (ordre 2026-10-26-1425, BACKLOG B145) : le même catalogue sans le gabarit de pydantic, et la
    description de chaque outil dite une fois (pydantic la recopie dans `parameters.description`), espaces du docstring
    ramenés à une seule. Mesure du 26/10 (`_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 3, sonde chez
    Scaleway sur le catalogue de la v2l) : 7 014 jetons ramenés à 4 357 (22 754 caractères à 14 125), et 0 erreur
    d'outil sur 47 appels compactés à l'éclaireur (section 4.2). Ce qui change pour le modèle : il ne lit plus qu'un champ
    facultatif peut valoir null ; il peut toujours l'omettre, pydantic le prend alors à None."""
    out = []
    for o in cat:
        f = o["function"]
        p = _schema_compact(f["parameters"])
        p.pop("description", None)
        out.append({**o, "function": {**f, "description": " ".join(f["description"].split()), "parameters": p}})
    return out


def catalogue(connaissance: bool = False, conversation: bool = False, fil: bool = False,
              metiers: bool = False, metiers_v06: bool = False, lot_v2: bool = False, eco: bool = False,
              compact: bool = False, l4: bool = False, memoire: bool = False, ma_liste: bool = False,
              licence_pro: bool = False) -> list[dict]:
    """Description envoyée au modèle, tirée des schémas Pydantic. `conversation` (étape 5) remplace le schéma de
    `mettre_a_jour_profil` à sa place ; sans lui, le catalogue est celui de l'étape 6 à l'octet près (section 13.5).
    `fil` (v2g) remplace les deux recherches à leur place et ajoute `suites` à la fin ; sans lui, le catalogue est
    celui de la v2f à l'octet près (test_catalogue_v2f_inchange). `compact` (v2o, lot vitesse L2) : `compacter` ; sans
    lui, le catalogue des versions antérieures reste à l'octet. `memoire` (v2w, CONTRAT-memoire 5.5) : schéma
    `MettreAJourMemoire` à sa place ; `ma_liste` : l'outil ajouté à la fin, seulement mémoire allumée et liste lue (5.5.5,
    D5) ; sans eux, le catalogue de la v2v reste à l'octet."""
    schemas = dict(TOUS_SCHEMAS if connaissance else SCHEMAS)
    if conversation:
        schemas["mettre_a_jour_profil"] = MettreAJourMemoire if memoire else MettreAJourProfilE5
    if fil:
        schemas.update(SCHEMAS_FIL)
    if metiers:     # v2h : ajouté à la fin, le reste du catalogue v2g à l'octet
        schemas.update(SCHEMAS_METIERS_V06 if metiers_v06 else SCHEMAS_METIERS)
        if metiers_v06:     # v2i, B26 : « cs » dans les types, chaque outil à sa place
            schemas.update(SCHEMAS_CS)
    if lot_v2 and connaissance:     # v2j : thème T0, à sa place dans le catalogue
        schemas.update(SCHEMAS_LOT_V2)
    if eco and metiers_v06:         # v2n (lot 1 éco-gestion) : type « dcg », masters sans « informatique et maths »
        schemas.update(SCHEMAS_ECO)
        if l4:                      # v2s (train P2, B221) : types du lot L4, chaque outil à sa place
            schemas.update(SCHEMAS_L4)
            if "metiers" in schemas:    # B232 : paramètre `famille`
                schemas.update(SCHEMAS_METIERS_L4)
            if licence_pro:             # licence pro à part entière (v2w) : type « licence_pro », chaque outil à sa place
                schemas.update(SCHEMAS_LP)
    if memoire and ma_liste:
        schemas["ma_liste"] = MaListe
    if sabotage() == "catalogue_outil_sans_phrase":     # témoin de la garde des phrases (tests/test_phrases_attente.py)
        schemas["outil_temoin_sans_phrase"] = LireFiche
    cat = [{"type": "function", "function": {"name": nom, "description": (m.__doc__ or "").strip(),
                                             "parameters": m.model_json_schema()}}
           for nom, m in schemas.items()]
    return compacter(cat) if compact and sabotage() != "catalogue_non_compacte" else cat


# ── Résultat d'un appel ────────────────────────────────────────────────────────────────────
@dataclass
class Resultat:
    texte: str
    valeurs: list[dict] = field(default_factory=list)   # {valeur, unite (pct|eur|places|effectif), id, cle, source_id}
    ids: list[str] = field(default_factory=list)        # formations rendues
    meta: dict = field(default_factory=dict)
    erreur: str | None = None


def _erreur_validation(e: ValidationError, schema: type[BaseModel]) -> str:
    morceaux = []
    for err in e.errors():
        loc = ".".join(str(x) for x in err["loc"])
        msg = err["msg"]
        attendues = (err.get("ctx") or {}).get("expected")
        if attendues and isinstance(err.get("input"), str):
            admises = re.findall(r"'([^']+)'", attendues)
            proches = difflib.get_close_matches(err["input"], admises, n=5, cutoff=0.4)
            msg += f" ; valeurs proches : {proches}" if proches else ""
        if err["type"] == "extra_forbidden":
            proches = difflib.get_close_matches(str(err["loc"][-1]), list(schema.model_fields), n=3, cutoff=0.5)
            msg = f"paramètre inconnu ; paramètres admis proches : {proches or sorted(schema.model_fields)}"
        morceaux.append(f"{loc} : {msg}")
    return "paramètres invalides : " + " | ".join(morceaux)


# ── Normalisation pour trouver_formation ───────────────────────────────────────────────────
_VIDES = {"le", "la", "les", "de", "du", "des", "d", "l", "un", "une", "a", "au", "aux", "en", "et", "ou", "pour",
          "sur", "dans", "the", "of", "site", "campus"}


# B76 : dans src/v2 et non dans src/base_c, pour rester sous src_v2_sha (l'empreinte que /health et le canary lisent).
def communes_composees(base: bc.Base, nom: str, departement: str | None = None) -> list[dict]:
    """B76 (ordre 2026-10-13-1117) : communes au nom composé qui commencent par `nom` (« Clermont » -> Clermont-Ferrand)
    et accueillent au moins une formation de la base. Des propositions, jamais un choix : mesure du 13/10 sur la base
    9b47dad5f5e5, 13 communes « Clermont-... », une seule accueille des formations."""
    sql = ("SELECT code_insee, nom, code_departement, region FROM commune c WHERE c.cle LIKE ? "
           "AND EXISTS (SELECT 1 FROM lieu l WHERE l.code_insee = c.code_insee)")
    args: list = [cle_nom(nom) + " %"]
    if departement:
        sql += " AND code_departement = ?"
        args.append(departement)
    return [dict(r) for r in base.con.execute(sql + " ORDER BY code_insee", args)]


_ARTICLES = re.compile(r"^(?:DE|DES|DU|EN|LA|LE|LES|L)\s+")


def _sans_articles(cle: str) -> str:
    while True:
        court = _ARTICLES.sub("", cle)
        if court == cle:
            return cle
        cle = court


def commune_par_complement(base: bc.Base, nom: str) -> dict | None:
    """B76 : « Saint-Denis de La Réunion » -> la commune « Saint-Denis » dont la région (ou le numéro de département) est le
    complément écrit par l'élève, si elle est seule à l'être ; sinon None (rien n'est choisi)."""
    mots = cle_nom(nom).split()
    for k in range(len(mots) - 1, 0, -1):
        queue = _sans_articles(" ".join(mots[k:]))
        if not queue:
            continue
        cands = bc.trouver_commune(base, " ".join(mots[:k]))
        retenues = [c for c in cands if _sans_articles(cle_nom(c["region"] or "")) == queue
                    or c["code_departement"] == queue]
        if len(retenues) == 1:
            return retenues[0]
    return None


_LICENCE_PRO = re.compile(r"\b(licences? pro(fessionnelles?)?|lp)\b")
_ALTERNANCE = re.compile(r"\b(en )?(alternance|apprentissage)\b")


def texte_licence_pro(texte: str) -> str | None:
    """Le texte sans « licence pro » / « licence professionnelle » / « LP » (ni « en alternance », que la source SISE ne
    renseigne pas, B454), ou None s'il ne nomme pas une licence pro."""
    t = normaliser(texte)
    if not _LICENCE_PRO.search(t):
        return None
    return " ".join(_ALTERNANCE.sub(" ", _LICENCE_PRO.sub(" ", t)).split())


def normaliser(texte: str) -> str:
    s = (texte or "").replace("œ", "oe").replace("Œ", "OE").replace("æ", "ae").replace("Æ", "AE").lower()
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"\b(?:[a-z]\.){2,}[a-z]?\.?", lambda m: m.group(0).replace(".", ""), s)  # I.U.T. -> iut
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])", " ", s)  # lyon1 -> lyon 1
    return re.sub(r"\s+", " ", s).strip()


# B763 : la parenthèse de lieu qui clôt le nom d'établissement Parcoursup (« (Lyon 7e Arrondissement - 69) », « (92) »).
_LIEU_PARCOURSUP = re.compile(r"\s*\((?:[^()]*-\s*)?(?:\d{2,3}|2A|2B)\)\s*$")


def mots_nom_parcoursup(etablissement: str | None, intitule: str | None, mots: set[str]) -> set[str]:
    """B763 (ordre 2026-11-30-0816, règle R1L3 retenue par Jarvis le 30/11) : les mots du nom Parcoursup d'une fiche
    (B733) que ses mots de recherche n'ont pas, pour que `trouver_formation` la retrouve par son nom de programme
    (« emlyon Global BBA », « EDC International track »). Ajoutés à `mots_trouver` seulement, jamais au filtre
    `intitule_contient` (il changerait de sens et un compte testé, B764) ni à l'affichage.

    Mesure (docs/couverture/b763/CONCEPTION.md, base 9956b97769a3, 30/11) : 371 requêtes « école + programme » sur 378
    retrouvées dans les 5 premières lignes, contre 113 ; 7 recherches témoins sur 179 qui bougent, aucun faux voisin.
    Étapes de la conception (même table) : sans la parenthèse de lieu ni les nombres (R1L), 3 737 fiches touchées au lieu
    de 24 106 (R1), même rappel (372 et 372 sur 378) ; puis mots de 3 lettres au moins (R1L3, la règle codée), 3 662 fiches
    et 371 sur 378 : « cs2i », coupé « cs 2 i », faisait sortir trois fiches sur « CS SNO » (seul faux voisin).
    Pas de filtre de fréquence : il coupait d'abord le nom de l'école (efrei, isen, insa ; 44 requêtes perdues à 50)."""
    texte = f"{_LIEU_PARCOURSUP.sub('', etablissement or '')} {intitule or ''}"
    return {w for w in normaliser(texte).split() if len(w) >= 3 and not w.isdigit() and w not in mots}


def termes(texte: str) -> list[list[list[str]]]:
    """Termes de la requête ; chaque terme = ses lectures (sigle déplié), chaque lecture = une suite de mots."""
    out = []
    for mot in normaliser(texte).split():
        if mot in _VIDES:
            continue
        lectures = [lec.split() for lec in SIGLES.get(mot, [])] or [[mot]]
        if [mot] not in lectures and mot not in SIGLES:
            lectures.append([mot])
        if mot in SIGLES_BASE and sabotage() != "sigles_base_ignores":
            lectures += [lec.split() for lec in SIGLES_BASE[mot]]   # le sigle lui-même reste une lecture
        out.append(lectures)
    return out


def _enrichissement() -> dict[str, str]:
    """B72 (ordre 2026-10-13-0836) : intitulé exact -> mots de discipline normalisés, lus dans
    `enrichissement_recherche.json` (écrit par `src.collect.enrichissement_recherche`, chaque mot avec sa source). Mesure
    du 13/10 sur la base 9b47dad5f5e5 : par « orthophonie », la recherche par intitulé rendait 0 des 22 certificats de
    capacité d'orthophoniste (docs/couverture/b72/MESURE-B72.md)."""
    out: dict[str, str] = {}
    for g in json.loads(Path(__file__).with_name("enrichissement_recherche.json").read_text(encoding="utf-8"))["groupes"]:
        for i in g["intitules"]:
            out[i] = f"{out.get(i, '')} {normaliser(g['mots'])}".strip()
    return out


ENRICHISSEMENT = _enrichissement()


# ── Les outils ─────────────────────────────────────────────────────────────────────────────
# B772 (banc vérité du 30/11, Q5) : « Coût : non disponible (aucune formation de ce lieu d'enseignement dans les données de
# l'Onisep) » est devenu « l'Institut Catholique ne publie pas le sien ». Un « non disponible » sur une chose que
# l'établissement publie lui-même porte la même réserve que l'alternance (« ce n'est pas la preuve que... »). Mesure du
# 30/11 sur la base servie 9956b97769a3, champ par champ et raison par raison (ordre 2026-11-30-2105) : `cout`, 11 554
# valeurs non disponibles, 10 raisons, toutes un manque de nos sources (Onisep, masters non renseignés, doubles
# diplômes) ; `sante.capacites_universite` et `sante.passage_universite`, 522 chacun « université hors des 10 dont les
# places publiées sont reprises ici ». Laissés de côté : une raison qui dit déjà ce qui a été consulté (« sur les pages
# consultées » : 9 et 223), les champs publiés par Parcoursup, MonMaster, InserSup ou InserJeunes (places, taux,
# candidats, insertion), et ceux dont la raison dit déjà que le chiffre est publié ailleurs (« chiffre publié sur la page
# officielle de la formation, pas encore repris ici »). Levier `absence_sans_reserve` : la ligne d'avant.
RESERVE_ABSENCE = {"cout": "ce n'est pas la preuve que l'établissement ne publie pas son coût",
                   "sante.capacites_universite": "ce n'est pas la preuve que l'université ne publie pas ses places",
                   "sante.passage_universite": "ce n'est pas la preuve que l'université ne publie pas de taux de passage"}


# B795 (B772 étendu ; éclaireur du train complet du 01/12, T-B490, psup:11817) : « Répartition des admis, bac général :
# non disponible (session 2025, chiffre publié sur la page officielle de la formation, pas encore repris ici) » est
# devenu « le BTS MCO du lycée AMEP ne publie pas la répartition de ses admis » : « non disponible » en tête a été lu, la
# raison non. La ligne commence désormais par où lire le chiffre, et dit que le manque est le nôtre. Les deux raisons
# sont celles qu'écrit la base (src/collect/base_etape_c.py, RAISON_PAGE_NON_LUE et RAISON_PAGE_NON_LUE_TEXTE), un test
# les compare. Mesure du 01/12 sur la base du train 06178b961537 (ordre 2026-12-01-0010) : la raison chiffrée porte
# 103 658 valeurs sur 11 champs, la raison texte 29 876 sur 3. « Le chiffre y est publié » est mesuré sur les pages
# Parcoursup et MonMaster déjà relevées, champ par champ (valeur disponible contre « la page publique n'affiche pas ce
# chiffre ») : répartition des admis par bac 2 788 contre 16, choisi d'intégrer 2 788 contre 16, pu recevoir une
# proposition 2 800 contre 4, ont postulé 2 800 contre 4, places et vœux de l'année en cours 3 190 et 2 804 contre 0,
# capacité MonMaster 2026 398 contre 0. Exclu : `candidats_classes` (1 838 contre 966 : le chiffre manque sur un tiers
# des pages relevées), dont les 35 valeurs gardent la raison de la base. La forme texte ne dit pas que la page existe.
# Levier `page_non_reprise_avant` : la ligne d'avant.
RAISON_PAGE_CHIFFRE = "chiffre publié sur la page officielle de la formation, pas encore repris ici"
RAISON_PAGE_TEXTE = "page officielle de la formation pas encore reprise ici"
PAGE_NON_REPRISE = {RAISON_PAGE_CHIFFRE: "le chiffre y est publié, c'est nous qui ne l'avons pas encore repris",
                    RAISON_PAGE_TEXTE: "nous ne l'avons pas encore reprise ici"}
PAGE_NON_REPRISE_EXCLUS = frozenset({"candidats_classes"})


def _page_non_reprise(champ: str, ligne: str) -> str:
    if champ in PAGE_NON_REPRISE_EXCLUS or sabotage() == "page_non_reprise_avant":
        return ligne
    for raison, dit in PAGE_NON_REPRISE.items():
        ligne = re.sub(r"non disponible \(([^()]*?)(?:, )?" + re.escape(raison) + r"\)",
                       lambda m: f"à lire sur la page officielle de la formation"
                                 f"{f' ({m.group(1)})' if m.group(1) else ''} : {dit}", ligne)
    return ligne


def reserve_absence(champ: str, entrees: list, ligne: str) -> str:
    ligne = _page_non_reprise(champ, ligne)
    r = RESERVE_ABSENCE.get(champ)
    if not r or sabotage() == "absence_sans_reserve":
        return ligne
    for _, v in entrees:
        raison = v.get("raison") or ""
        if v.get("statut") != "disponible" and raison and "pages consultées" not in raison:
            ligne = ligne.replace(f"{raison})", f"{raison} ; {r})", 1)
    return ligne


# B780 (banc vérité du 30/11, V-INF-05 t2) : « tu paies pour entrer sans sélection », sur deux fiches dont l'en-tête dit
# « formation sélective », taux d'accès 83 % et 85 % ; la non sélective a une définition (src/v2/sante.py,
# `definition_non_selective`), la sélective n'en avait aucune. Sources LUES le 30/11 dans le corpus de procédures, hors
# ligne (copies de data/procedures/copies/, empreintes de data/procedures/sources.json, relevés de Jarvis du 27/09/2026) :
# la page de Parcoursup qui dit comment les formations examinent les candidatures (l. 72) et l'art. D612-1-14 du code de
# l'éducation (l. 79 de la copie). Les citations sont posées ici, dans src/v2 (sous src_v2_sha), et un test les relit
# dans les copies. Texte à valider par Matteo : la phrase de tête et sa dernière proposition (le taux d'accès), qui
# s'appuie sur la définition du taux d'accès de la base (« la part des candidats classés jusqu'au rang du dernier
# appelé »). Mesure du 30/11 sur la base servie : 10 233 fiches Parcoursup sélectives ont un taux d'accès disponible.
# Levier `selective_sans_definition` : rien (la forme d'avant).
CITATIONS_SELECTIVE = (
    {"source_id": "psup-examen-candidatures", "sha": "7274f1fadf43",
     "reference": "Parcoursup, « Comment les formations examinent les candidatures ? »",
     "citation": "Pour les autres formations, dites sélectives : la commission d’examen des vœux ou jury examine et classe "
                 "les candidatures à partir des critères préalablement définis et affichés aux candidats."},
    {"source_id": "legi-d612-1-phase-principale", "sha": "7bda981fb01d",
     "reference": "Code de l'éducation, art. D612-1-14, I",
     "citation": "Lorsque la formation demandée est sélective, la décision du chef d'établissement dispensant cette "
                 "formation peut être négative."})


# La phrase de tête, seul texte de la définition qui n'est pas une citation : c'est elle que Matteo valide ou réécrit
# (demande de Jarvis du 30/11). Servie : DEFINITION_SELECTIVE_TETE_SIMPLE, la fin simple choisie par Matteo le 01/12
# (décisions 16166 à 16177, ordre 2026-12-01-0832). DEFINITION_SELECTIVE_TETE, la première rédaction, reste nommée et
# n'est plus servie.
DEFINITION_SELECTIVE_TETE = ("la commission d'examen des vœux ou le jury examine et classe les candidatures, et la décision "
                             "de l'établissement peut être négative ; un taux d'accès, même élevé, dit jusqu'où le "
                             "classement a été appelé, pas que la formation prend sans sélection.")
DEFINITION_SELECTIVE_TETE_SIMPLE = ("la commission d'examen des vœux ou le jury examine et classe les candidatures, et la "
                                    "décision de l'établissement peut être négative ; un taux d'accès, même élevé, ne veut "
                                    "pas dire que la formation prend sans sélection.")


def definition_selective(tete: str = DEFINITION_SELECTIVE_TETE_SIMPLE) -> str:
    cites = " ".join(f"{c['reference']} : « {c['citation']} »" for c in CITATIONS_SELECTIVE)
    copies = " ; ".join(f"{c['source_id']} (copie du 27/09/2026, sha256 {c['sha']})" for c in CITATIONS_SELECTIVE)
    return f"- Définition, formation sélective : {tete} {cites} Sources : {copies}."


def _selective_avec_taux(fiche: dict) -> bool:
    """« formation sélective » qui a un taux d'accès disponible (B780)."""
    return fiche["formation"].get("selectivite") == "formation sélective" and any(
        k.startswith("taux_acces@") and isinstance(e, dict) and e.get("statut") == "disponible"
        for k, e in fiche["valeurs"].items())


def _non_selective_sous_100(fiche: dict) -> bool:
    """« formation non sélective » dont le taux d'accès de la session la plus récente est inférieur à 100 %."""
    if fiche["formation"].get("selectivite") != "formation non sélective":
        return False
    taux = sorted((k, e) for k, e in fiche["valeurs"].items() if k.startswith("taux_acces@")
                  and isinstance(e, dict) and e.get("statut") == "disponible" and e.get("valeur") is not None)
    return bool(taux) and float(taux[-1][1]["valeur"]) < 100


class Outils:
    """Une connexion SQLite par fil (sqlite3 ne partage pas une connexion entre fils)."""

    def __init__(self, chemin_base: Path | str = bc.BASE_DEFAUT, recherche: str = "mixte", conversation: bool = False,
                 fil: bool = False, l4: bool = True):
        self.chemin = Path(chemin_base)
        self.recherche = recherche          # chercher_connaissance : « mixte » (6 ter.5) ou « lexicale »
        self.conversation = conversation    # étape 5 : schéma MettreAJourProfilE5 et mise à jour partielle
        self._corpus = None
        self._local = threading.local()
        b = bc.Base.ouvrir(self.chemin)
        self.notions_base = {r[0] for r in b.con.execute("SELECT champ FROM champ")}
        self.libelles = {r[0]: r[1] for r in b.con.execute("SELECT champ, libelle FROM champ")}
        self.index = self._indexer(b)
        self.par_id = {f["id"]: f for f in self.index}
        self._homonymes = self._grouper_homonymes(b)
        self.filieres_admises = [x for x, _ in bc.lister_valeurs(b, "filiere")]
        # v2s (train P2, B221) : types du lot L4 filtrables. Vrai par défaut : ce code ne sert que la v2s, et une base L4
        # n'ouvre pas sans eux ; le serveur passe `avec_l4()`. `catalogue` garde l4=False par défaut (catalogues antérieurs
        # à l'octet).
        self.l4 = l4
        verifier_types(bc.types_admis(b), l4=l4)
        self.fil = False
        self.metiers_actif = False
        self.metiers_v06 = False
        self.cs_filiere: dict[str, str] = {}               # B26 : fiche CS -> sa filière (activer_metiers)
        self.filieres_cs: dict[str, frozenset] = {}         # B26, M3 : filière de CS -> ses mots
        # Lot 1 éco-gestion (B119) : périmètre calculé depuis la base, en v2n seulement (activer_perimetre) ; avant, la
        # phrase figée d'une recherche vide.
        self.perimetre = None
        self.perimetre_vide = PERIMETRE_VIDE
        # Lot 1 éco-gestion : fiches du type calculé « dcg » (bc.TYPES_CALCULES), pour trouver_formation et lister_valeurs.
        self.dcg_ids = frozenset(r[0] for r in b.con.execute(
            f"SELECT f.id FROM formation f WHERE {bc.TYPES_CALCULES['dcg']}"))
        # Licence pro à part entière (Matteo 15610) : fiches du type calculé « licence_pro », pour trouver_formation.
        self.lp_ids = frozenset(r[0] for r in b.con.execute(
            f"SELECT f.id FROM formation f WHERE {bc.TYPES_CALCULES['licence_pro']}"))
        # B240 : établissement Paysage de chaque fiche (cartographie Parcoursup, MonMaster), quand la base le porte ; et
        # les fiches à l'étranger qui en ont un (3 sur 21 sur la base L4, mesure du 28/10).
        self.paysage_de = dict(b.con.execute(
            "SELECT i.noeud_id, i.valeur FROM identifiant i JOIN formation f ON f.id = i.noeud_id "
            "WHERE i.systeme = 'paysage'"))
        self.etranger_paysage = frozenset(r[0] for r in b.con.execute(
            "SELECT id FROM lieu WHERE rang = 1 AND code_departement = '99'") if r[0] in self.paysage_de)
        # Lot Dauphine, F1 (CONCEPTION-F1.md, B329) : fiches nées d'un site d'université, hors rangement national
        # (conception B). La recherche les trouve par leur année, le domaine de leur clé et leur lieu.
        self.site: dict[str, dict] = {}
        for fid, annee, nature_, millesime, dom, dep, region in b.con.execute(
                "SELECT f.id, json_extract(n.attributs_json, '$.annee'), json_extract(n.attributs_json, '$.nature'), "
                "json_extract(n.attributs_json, '$.annee_universitaire'), "
                "(SELECT i.valeur FROM identifiant i WHERE i.noeud_id = f.id AND i.systeme = 'domaine_cle_site'), "
                "(SELECT l.code_departement FROM lieu l WHERE l.id = f.id AND l.rang = 1), "
                "(SELECT l.region FROM lieu l WHERE l.id = f.id AND l.rang = 1) "
                "FROM formation f JOIN noeud n ON n.noeud_id = f.id WHERE f.espace = 'univ'"):
            self.site[fid] = {"annee": annee, "cle": _REGLES_PERIMETRE["inclusion"].get(dom) if dom else None,
                              "departement": dep, "region": region, "nature": nature_, "millesime": millesime}
        # V3b couche 1, C3 : les fiches d'école (nature « ecole ») ont leur bloc, pas celui des sites d'université.
        from src.v2 import ecoles as ec
        ec.charger(self, b.con)
        # D-R1-2 : fiches « autre » qui disent le grade de licence ou de master (GRADE_PAR_LIBELLE).
        self.grade = {t: frozenset(r[0] for r in b.con.execute(f"SELECT f.id FROM formation f WHERE {c}"))
                      for t, c in _grade_par_libelle().items()}
        b.fermer()
        if fil:
            self.activer_fil()

    def activer_fil(self) -> None:
        """v2g (F2) : filtre domaines, outil suites, contrôle C4. La v2g lit les vues du fil des maths (base F1,
        contrat débouchés v1.5) : une base sans elles est refusée au démarrage plutôt qu'à la première question."""
        b = bc.Base.ouvrir(self.chemin)
        try:
            vues = {r[0] for r in b.con.execute("SELECT name FROM sqlite_master WHERE type = 'view'")}
            if not {"lien_lu", "rangement_lu"} <= vues:
                raise ValueError(f"base sans lien_lu ou rangement_lu ({self.chemin}) : la v2g demande la base F1")
            principaux = {r[0] for r in b.con.execute("SELECT DISTINCT cle FROM rangement_lu WHERE role = 'principal'")}
            hors = sorted(principaux - set(get_args(DomaineCle)))
            if hors and sabotage() != "domaines_figes":
                raise ValueError(f"domaines principaux de la base absents de DomaineCle ({hors}) : leur forme de phrase "
                                 "manque dans src/v2/perimetre.json")
            # Train P1 (B195) : rôles de rangement par fiche et par clé, lus une fois dans la vue récursive. Mesure du 27/10
            # (profil sur la v2p, docs/couverture/l1/RAPPORT-L1.md) : une requête par fiche faisait 83 ms des 121 ms
            # d'une recherche éco à Paris ; mesure avant/après sur la base L3 : docs/couverture/p1/mesures/.
            self.rangements: dict[str, dict[str, set[str]]] = {}
            for fid, role, cle in b.con.execute("SELECT id, role, cle FROM rangement_lu"):
                self.rangements.setdefault(fid, {}).setdefault(cle, set()).add(role)
            self.lexique_masters = lexique_masters(b)
            self.mention_de = {r[0]: r[1] for r in b.con.execute(
                "SELECT id, filiere FROM formation WHERE espace = 'mm' AND filiere IS NOT NULL")}
            self.masters_par_mention: dict[str, int] = {}
            self.masters_par_mention_sp: dict[str, int] = {}
            for m in self.mention_de.values():
                self.masters_par_mention[norme_libelle(m)] = self.masters_par_mention.get(norme_libelle(m), 0) + 1
                cle = _sans_pluriel(norme_libelle(m))
                self.masters_par_mention_sp[cle] = self.masters_par_mention_sp.get(cle, 0) + 1
            # M11 (relecture de la prod) : la base porte-t-elle des poursuites Onisep ? Sinon `suites` n'en dit rien.
            self.poursuites_en_base = b.con.execute(
                "SELECT 1 FROM lien WHERE nature = 'poursuite_onisep' LIMIT 1").fetchone() is not None
        finally:
            b.fermer()
        self.fil = True

    def activer_perimetre(self) -> None:
        """v2n (lot 1 éco-gestion, B119) : phrase de périmètre et note des domaines non couverts, tirées de la base."""
        from src.v2.perimetre import Perimetre
        b = bc.Base.ouvrir(self.chemin)
        try:
            self.perimetre = Perimetre.depuis_base(b.con)
        finally:
            b.fermer()
        self.perimetre_vide = self.perimetre.phrase_vide()

    def _note_perimetre(self, nom: str, params) -> str | None:
        """R3 (contrat éco-gestion) : une recherche qui nomme un domaine non couvert (« licence de droit ») reçoit une
        note ; ses résultats, s'il y en a, sont des fiches rangées aussi dans un domaine couvert (doubles licences)."""
        if self.perimetre is None or nom not in ("chercher_formations", "chercher_masters", "trouver_formation"):
            return None
        demande = " ".join(str(x) for x in (getattr(params, "intitule_contient", None),
                                            getattr(params, "mention_contient", None), getattr(params, "texte", None),
                                            *(getattr(params, "filieres", None) or [])) if x)
        cles = [*self.perimetre.nommes(demande),
                *[d for d in (getattr(params, "domaines", None) or []) if d in self.perimetre.non_couverts]]
        cles = list(dict.fromkeys(cles))
        return self.perimetre.note(cles) if cles else None

    def activer_memoire(self) -> None:
        """v2w (CONTRAT-memoire v1.4, 5.5) : `mettre_a_jour_profil` propose au lieu d'écrire une case remplie, et `ma_liste`
        existe quand le tour l'offre. Demande `conversation=True` (schéma de l'étape 5 et mise à jour partielle)."""
        if not self.conversation:
            raise ValueError("activer_memoire demande des outils construits avec Outils(conversation=True)")
        self.memoire = True

    def activer_licence_pro(self) -> None:
        """v2w, licence pro à part entière (Matteo 15610) : type calculé « licence_pro » filtrable ; les fiches de licence
        pro (année « LP ») ne sont jointes qu'à une recherche de ce type."""
        self.licence_pro = True

    def activer_lot_v2(self) -> None:
        """v2j : chercher_connaissance accepte le thème T0 (fiche de Claire)."""
        self.lot_v2 = True

    def activer_metiers(self, v06: bool = False) -> None:
        """v2h : outil metiers et contrôle C5, sur la v2g. La base doit porter les vues métiers ; une base sans elles est
        refusée au démarrage. `v06` (v2i, contrat Métiers v0.6) : sortie en enregistrements cités [[id]], et refus de
        démarrer si deux données partagent un identifiant."""
        from src.v2 import metiers as mt
        if not self.fil:
            raise ValueError("la v2h s'ajoute à la v2g : activer_fil d'abord")
        b = bc.Base.ouvrir(self.chemin)
        try:
            mt.verifier_base(b.con)
            if v06:
                mt.cles_enregistrements(b.con)
            self.table_metiers = mt.table_noms(b.con)
            self.lexique_metiers = mt.lexique(b.con, self.table_metiers)
            self.lexique_diplomes = mt.lexique_diplomes(b.con)          # v0.5 (G3) : diplômes nommés avec un métier
            cond_cs = " OR ".join([bc.TYPES_CALCULES["cs"], *_cs_par_intitule().values()])      # M6c
            self.cs_filiere = {r[0]: r[1] for r in b.con.execute(
                f"SELECT f.id, f.filiere FROM formation f WHERE {cond_cs} ORDER BY f.id")}
            self.filieres_cs = {fil: frozenset(normaliser(fil).split()) - MOTS_VIDES_FILIERE
                                for fil in sorted(set(self.cs_filiere.values()))}
        finally:
            b.fermer()
        self.metiers_actif = True
        self.metiers_v06 = v06

    # connexions
    @property
    def base(self) -> bc.Base:
        if getattr(self._local, "base", None) is None:
            self._local.base = bc.Base.ouvrir(self.chemin)
            self._local.formats = Formats(self._local.base, [], sabotage="")
        return self._local.base

    @property
    def corpus(self):
        if self._corpus is None:
            from src.v2.connaissance import Corpus
            self._corpus = Corpus()
        return self._corpus

    @property
    def formats(self) -> Formats:
        self.base  # noqa: B018 - ouvre la connexion du fil
        return self._local.formats

    @staticmethod
    def _indexer(b: bc.Base) -> list[dict]:
        lieux: dict[str, list[dict]] = {}
        for r in b.con.execute("SELECT id, commune, code_insee, lat, lon FROM lieu ORDER BY id, rang"):
            lieux.setdefault(r["id"], []).append(dict(r))
        # Lot Dauphine (B332 (a), Jarvis 30/10) : alias de recherche relus d'un site d'université (« MIDO »), comptés comme
        # des mots enrichis (une correspondance littérale passe avant, comme pour B72), jamais affichés.
        alias: dict[str, str] = {}
        alias_un: dict[str, list[str]] = {}       # chaque nom de recherche à part (départage par l'expression entière)
        # Domaines et métiers liés des écoles (`alias_metier_ecole`, arbitrage de Jarvis du 18/11) : lus par
        # trouver_formation seulement, jamais par le filtre de discipline (faux voisins de B72, « informatique » rendait
        # des écoles de commerce). Levier `metiers_dans_filtre` : comptés comme les autres noms, comme avant.
        metiers_ecole: dict[str, str] = {}
        if sabotage() != "alias_site_ignore":
            # V3b couche 1, C3 : les noms de recherche des écoles (intitulé Onisep, titre RNCP, sigles, domaines et métiers
            # liés de l'Onisep) comptent comme ceux d'un site d'université (B517 ; retour de Matteo 15742).
            for fid, sy, val in b.con.execute("SELECT noeud_id, systeme, valeur FROM identifiant WHERE systeme IN "
                                              "('alias_recherche_site', 'alias_recherche_ecole', 'alias_nom_ecole', "
                                              "'alias_metier_ecole')"):
                if sy == "alias_metier_ecole" and sabotage() != "metiers_dans_filtre":
                    metiers_ecole[fid] = f"{metiers_ecole.get(fid, '')} {normaliser(val)}".strip()
                    continue
                alias[fid] = f"{alias.get(fid, '')} {normaliser(val)}".strip()
                if sy == "alias_nom_ecole":         # noms de l'établissement seulement (départage par l'expression)
                    alias_un.setdefault(fid, []).append(normaliser(val))
        out = []
        nom_lu = sabotage() != "nom_parcoursup_non_lu"      # B763, voir `mots_nom_parcoursup`
        # B733 : une base d'avant le 29/11 n'a pas les deux colonnes ; ses fiches n'ont alors pas de nom Parcoursup.
        cols = {r[1] for r in b.con.execute("PRAGMA table_info(formation)")}
        noms_pc = ", ".join(c if c in cols else f"NULL AS {c}" for c in ("etablissement_parcoursup", "intitule_parcoursup"))
        for f in b.con.execute("SELECT id, intitule, etablissement, filiere, specialite, type, type_libelle, espace, "
                               f"domaine_regle, {noms_pc} FROM formation ORDER BY id"):
            ls = lieux.get(f["id"], [])
            botte = " ".join(filter(None, [f["intitule"], f["etablissement"], f["filiere"], f["specialite"], f["type"],
                                           f["type_libelle"], *[x["commune"] for x in ls]]))
            mots = set(normaliser(botte).split())
            enrichi = f"{ENRICHISSEMENT.get(f['intitule'], '')} {alias.get(f['id'], '')}".strip()
            out.append({"id": f["id"], "intitule": f["intitule"], "etablissement": f["etablissement"],
                        "type": f["type"], "espace": f["espace"], "commune": (ls or [{}])[0].get("commune"),
                        "codes_insee": {x["code_insee"] for x in ls}, "mots": mots,
                        "enrichi_norm": enrichi, "mots_enrichis": mots | set(enrichi.split()),
                        "mots_trouver": mots | set(enrichi.split()) | set(metiers_ecole.get(f["id"], "").split())
                        | (mots_nom_parcoursup(f["etablissement_parcoursup"], f["intitule_parcoursup"], mots)
                           if nom_lu else set()),
                        "coords": [(x["lat"], x["lon"]) for x in ls if x["lat"] is not None],
                        "etab_norm": normaliser(f["etablissement"] or ""), "specialite": f["specialite"],
                        "alias_norms": alias_un.get(f["id"], []),
                        "filiere": f["filiere"], "domaine_regle": f["domaine_regle"],   # B212 (prepas.py)
                        "type_libelle": f["type_libelle"],     # M6b, M6e (relecture de la prod) : _designation
                        "nom_parcoursup": (f["etablissement_parcoursup"], f["intitule_parcoursup"]),   # B733
                        "intitule_norm": normaliser(f["intitule"] or "")})
        return out

    # exécution
    def executer(self, nom: str, arguments: str | dict | None, etat=None, embed=None) -> Resultat:
        """Relecture d'affichage V3b (18/11, point 7) : aucun tiret long dans une sortie d'outil. Les intitulés officiels
        en portent (Parcoursup, Dauphine : « Comptabilité, demi-cadratin, Contrôle- Audit », S-09, S-10, S-31 ; 126 fiches de la base du
        train, mesure du 18/11) ; le modèle les recopiait. Un seul point de passage pour toutes les sorties ; le texte
        seul est touché, les valeurs structurées gardent l'intitulé de la base. Levier `tiret_long_garde`."""
        r = self._executer(nom, arguments, etat, embed)
        if sabotage() != "tiret_long_garde" and r.texte:
            r.texte = sans_tiret_long(r.texte)
        return r

    def _executer(self, nom: str, arguments: str | dict | None, etat=None, embed=None) -> Resultat:
        connus = {**TOUS_SCHEMAS, **SCHEMAS_FIL} if self.fil else TOUS_SCHEMAS
        if self.metiers_actif:
            connus = {**connus, **SCHEMAS_METIERS}
        if self.metiers_v06 and sabotage() != "cs_non_filtrable":
            connus = {**connus, **SCHEMAS_CS}
        if getattr(self, "lot_v2", False):
            connus = {**connus, **SCHEMAS_LOT_V2}
        if self.perimetre is not None and self.metiers_v06:
            connus = {**connus, **SCHEMAS_ECO, **(SCHEMAS_L4 if self.l4 else {}),
                      **(SCHEMAS_METIERS_L4 if self.l4 and self.metiers_actif else {})}
            if self.l4 and getattr(self, "licence_pro", False):     # v2w : type « licence_pro » (Matteo 15610)
                connus = {**connus, **SCHEMAS_LP}
        if nom == "ma_liste" and getattr(self, "memoire", False) and getattr(getattr(etat, "tour_memoire", None),
                                                                            "liste_offerte", False):
            return self._ma_liste(arguments, etat)
        if nom not in connus:
            proches = difflib.get_close_matches(nom, list(connus), n=3, cutoff=0.4)
            return Resultat(texte=f"erreur : outil {nom!r} inconnu ; outils proches : {proches}", erreur="outil_inconnu")
        if nom == "mettre_a_jour_profil" and self.conversation:
            return self._maj_profil_e5(arguments, etat)
        schema = connus[nom]
        try:
            args = json.loads(arguments) if isinstance(arguments, str) else (arguments or {})
            if isinstance(args, str):   # arguments encodés deux fois (palier 0, F-R01, 7e appel)
                args = json.loads(args)
            params = schema.model_validate(_objets_decodes(args, schema))
        except ValueError as e:
            texte = (_erreur_validation(e, schema) if isinstance(e, ValidationError)
                     else "erreur : arguments illisibles (JSON attendu)")
            return Resultat(texte=f"erreur : {texte}", erreur="parametres_invalides")
        try:
            if nom == "chercher_connaissance":
                from src.v2 import ecoles as ec
                return ec.apres_outil(self, nom, params, self.chercher_connaissance(params, etat, embed), etat)
            r = getattr(self, nom)(params, etat)
            from src.v2 import ecoles as ec
            r = ec.apres_outil(self, nom, params, r)
        except bc.FiltreInvalide as e:
            r = Resultat(texte=f"erreur : {e}", erreur="filtre_invalide")
        note = self._note_perimetre(nom, params)
        if note:
            r.texte = f"{r.texte}\n{note}"
        return r

    # résolution de communes (noms ou codes INSEE)
    def _commune(self, nom: str, departement: str | None = None) -> str:
        if re.fullmatch(r"\d[\dAB]\d{3}", nom.strip()):
            return nom.strip()
        cands = bc.trouver_commune(self.base, nom, departement)
        if len(cands) == 1:
            return cands[0]["code_insee"]
        strict = sabotage() == "commune_stricte"
        if not cands:
            c = None if strict or departement else commune_par_complement(self.base, nom)
            if c:                                   # B76 : le complément écrit par l'élève désigne une commune seule
                return c["code_insee"]
            cles = [r[0] for r in self.base.con.execute("SELECT DISTINCT nom FROM commune")]
            proches = difflib.get_close_matches(nom, cles, n=5, cutoff=0.7)
            raise bc.FiltreInvalide(f"commune {nom!r} introuvable ; communes proches : {proches}")
        liste = ", ".join(f"{c['nom']} ({c['code_departement']}, {c['code_insee']})" for c in cands)
        composees = [] if strict else communes_composees(self.base, nom, departement)
        autres = (" ; communes au nom composé qui accueillent des formations : "
                  + ", ".join(f"{c['nom']} ({c['code_departement']}, {c['code_insee']})" for c in composees)
                  if composees else "")
        raise bc.FiltreInvalide(f"commune {nom!r} homonyme : {liste}{autres} ; préciser le département ou le code INSEE")

    def _rendu_recherche(self, res: dict) -> Resultat:
        f = self.formats
        ap = res["filtres_appliques"]
        entete = [f"Filtres appliqués : {json.dumps(ap, ensure_ascii=False)}",
                  f"{res['nb_resultats']} formation(s) trouvée(s)"
                  + (f", liste tronquée aux {res['limite']} premières" if res["tronque"] else "")
                  + (f" ; {res['ecartees_non_disponible']} écartée(s) faute de valeur publiée"
                     if res["ecartees_non_disponible"] else "")]
        if res.get("par_type"):   # filtre domaines (v2g) seulement : absent, l'en-tête est celui de la v2f
            entete.append("Par type : " + ", ".join(f"{t} {n}" for t, n in res["par_type"].items()))
        if res.get("ordre") and res["nb_resultats"] > 1:
            entete.append(_ligne_ordre(res["ordre"], res["tronque"]))
        sources: list[str] = []
        lignes, valeurs, ids = [], [], []
        for it in res["resultats"]:
            ids.append(it["id"])
            dist = f" | {str(it['distance_km']).replace('.', ',')} km" if it.get("distance_km") is not None else ""
            if lieu_a_verifier(it.get("lieux")):         # M16 : ville et point se contredisent, rien n'est composé
                dist = f" | {LIEU_A_VERIFIER}"
            chiffres = [f._ligne_champ(ch, ent, sources, avec_definition=False)[2:]
                        for ch, ent in f._par_champ(it["valeurs"]).items()]
            lignes.append(f"- [{it['id']}] {self._nom_liste(it['id'], it['intitule'])} | {it['etablissement']} | "
                          f"{it['commune']}{dist}" + (" : " + " ; ".join(chiffres) if chiffres else ""))
            valeurs += _valeurs_structurees(it["id"], it["valeurs"], self.libelles)
        lignes = _homonymes_marques(lignes)
        if res["nb_resultats"] == 0:
            entete.append(self.perimetre_vide)
        texte = "\n".join(entete + lignes + ([f._legende(sources)] if sources else []))
        meta = {k: res[k] for k in ("nb_resultats", "tronque", "limite", "ecartees_non_disponible")} | {"filtres": ap}
        meta |= {k: res[k] for k in ("filieres_depliees", "par_type") if res.get(k)}
        return Resultat(texte=texte, valeurs=valeurs, ids=ids, meta=meta)

    def _pres_de(self, p: PresDe | None) -> dict | None:
        return None if p is None else {"code_insee": self._commune(p.commune, p.departement), "rayon_km": p.rayon_km}

    def _filieres(self, filieres: list[str] | None) -> tuple[list[str] | None, dict]:
        """T1 (CONTRAT-etape4, section 7) : une filière inconnue qui est un sigle (« CIEL ») est dépliée vers les
        filières de la base qui contiennent sa lecture. Mesure du 26/09 (V-INF-03) : « CIEL » était refusé, avec pour
        valeurs proches FCIL et PCSI, alors que 5 BTS CIEL existent à Rennes et Bruz. Sinon, la filière passe telle
        quelle et `src/base_c/outils.py` lève l'erreur avec les valeurs proches."""
        if not filieres:
            return filieres, {}
        out, depliees = [], {}
        for fil in filieres:
            lectures = SIGLES.get(normaliser(fil), []) if fil not in self.filieres_admises else []
            trouvees = [a for a in self.filieres_admises if any(_contient(normaliser(a), lec) for lec in lectures)]
            if trouvees:
                depliees[fil] = trouvees
            out += trouvees or [fil]
        return list(dict.fromkeys(out)), depliees

    # Lot PASS/LAS (A3, A5) : mots qui disent la voie santé et ne sont pas à chercher dans un intitulé.
    _MOTS_SANTE = {"pass", "las", "l", "as", "paces", "premiere", "annee", "commune", "de", "des", "d", "aux", "etudes",
                   "etude", "medecine", "sante", "acces", "specifique", "parcours", "licence", "avec", "option",
                   "pharmacie", "maieutique", "odontologie", "sage", "femme", "medecin", "dentaire", "chirurgie", "faire",
                   "en", "1re", "1ere", "la", "le", "les", "une", "un"}
    _FILIERES_SANTE = {"medecine", "pharmacie", "maieutique", "odontologie", "sage", "femme", "dentaire", "chirurgie",
                       "medecin"}

    def _texte_sante(self, texte: str | None) -> tuple[list[str], str, str] | None:
        """(types, reste du texte, note) si le texte demande un PASS, une LAS, ou « médecine » seul (on n'y entre pas
        après le bac), sinon None. Mesure du 10/10 (test d'accès) : « PACES », « médecine à Grenoble », « première année
        de médecine » ne menaient à aucun PASS ; « licence accès santé droit » et « L.AS psycho » mêlaient PASS et LAS au
        même score ; « LAS » par intitulé ne trouvait que 63 fiches sur 513."""
        from src.v2 import sante as st
        if not self.metiers_v06 or not texte or sabotage() == "sante_acces_ignore":
            return None
        mots = st._norme(texte).split()
        voie = st.voie_demandee(texte)
        utiles = set(mots) - {"etudes", "etude", "de", "des", "faire", "en", "premiere", "annee", "1re", "1ere", "la",
                              "le", "les"}
        if not voie and not (utiles and utiles <= self._FILIERES_SANTE):
            return None
        types = {"PASS": ["pass"], "LAS": ["las"]}.get(voie or "", ["pass", "las"])
        reste = " ".join(m for m in mots if m not in self._MOTS_SANTE)
        note = ("Lu comme une demande de " + {"PASS": "PASS", "LAS": "LAS (licence avec accès santé)"}.get(
            voie or "", "PASS ou LAS") + " : on n'entre pas directement en médecine, pharmacie, maïeutique ou "
                "odontologie après le bac ; on y candidate en 2e année depuis un PASS ou une LAS." + st.note_reforme())
        if "paces" in mots:
            note += " La PACES n'existe plus depuis 2020 : elle a été remplacée par le PASS et la LAS."
        return types, reste, note

    def _cupge_par_intitule(self, f: dict) -> bool:
        """B31 (CUPGE_PAR_INTITULE) : une fiche « CUPGE - » typée « autre » est une CUPGE (v2i)."""
        return (self.metiers_v06 and sabotage() != "prepa_cupge_type_stocke"
                and (f.get("intitule") or "").startswith("CUPGE - "))

    def _intitule_prepa(self, p: ChercherFormations) -> tuple[ChercherFormations, str] | None:
        """Lot prépas, A3 (D4, Matteo 11993) : un intitulé qui nomme une prépa autrement que par l'intitulé de ses fiches
        (« CPGE - MPSI ») est lu comme elle. Mesure du 09/10 (test d'accès) : le nom complet de la MPSI rendait 10
        licences d'un nom voisin et 0 MPSI ; « classe préparatoire » rendait 2 CUPGE et 0 CPGE ; « prépa maths », 0."""
        from src.v2 import prepas as pp
        if not self.metiers_v06 or not p.intitule_contient or sabotage() == "prepa_mentions_ignorees":
            return None
        voie = pp.voie_demandee(p.intitule_contient)
        if voie is None and p.types and set(p.types) <= {"cpge", "cupge"}:
            # Lot 1 éco-gestion : le type demandé dit déjà la prépa (« D2 » avec types = cpge).
            voie = pp.voie_demandee(f"prépa {p.intitule_contient}")
        n = pp._norme(p.intitule_contient)          # pas `normaliser`, qui coupe « mp2i » en « mp 2 i »
        if voie in ("MPSI", "MP2I"):
            if n == voie.lower():                   # le sigle lui-même : la recherche d'avant, inchangée
                return None
            maj = {"intitule_contient": voie, "types": p.types or ["cpge"]}
        elif voie in ("ECG", "ECT", "D1", "D2"):
            # Lot 1 éco-gestion (B118) : la voie éco lue comme les fiches l'écrivent (« CPGE - ECG - ... », « CPGE - ENS
            # Rennes D1 »). Mesure du 22/10 (test d'accès) : « prépa ECG » rendait 20 prépas dont 4 ECG.
            motif = {"D1": "ENS Rennes D1", "D2": "ENS Cachan D2"}.get(voie, voie)
            if n == motif.lower():                  # le motif lui-même : la recherche d'avant, inchangée
                return None
            maj = {"intitule_contient": motif, "types": p.types or ["cpge"]}
        elif voie == "ECO":
            # « prépa éco », « prépa école de commerce » : les prépas rangées en économie et gestion.
            maj = {"intitule_contient": None, "types": p.types or ["cpge", "cupge"]}
            if not getattr(p, "domaines", None):
                maj["domaines"] = ["eco_gestion"]
        elif voie in ("CPGE", "CUPGE"):
            maj = {"intitule_contient": None, "types": p.types or (["cupge"] if voie == "CUPGE" else ["cpge", "cupge"])}
            dom = [d for d, m in (("maths", r"\bmath"), ("info", r"\binfo")) if re.search(m, n)]
            if dom and not getattr(p, "domaines", None):
                maj["domaines"] = dom
        else:
            return None
        lu = ", ".join(f"{k} = {v}" for k, v in maj.items() if v)
        return p.model_copy(update=maj), lu

    def _prepas_secondaires(self, p, kw: dict, res: dict) -> str | None:
        """Lot prépas, A4 (D4) : une recherche de prépas filtrée par domaine ne voit que le rangement principal ; les
        prépas rangées dans ce domaine en secondaire sont comptées à part. Mesure du 09/10 : « prépa info » (cpge,
        domaine info) rendait 0, alors que les 41 MP2I sont rangées en informatique en secondaire."""
        if (not self.metiers_v06 or not p.types or not set(p.types) <= {"cpge", "cupge"} or not kw.get("domaines")
                or sabotage() == "prepa_mentions_ignorees"):
            return None
        autres = {k: v for k, v in kw.items() if k not in ("domaines", "tri")}
        tous = bc.chercher_formations(self.base, limite=None, **autres)["resultats"]
        deja = {x["id"] for x in res["resultats"]} if not res.get("tronque") else set()
        cles = kw["domaines"]
        par_fil: dict[str, int] = {}
        for x in tous:
            if x["id"] in deja:
                continue
            roles = self._roles(x["id"], cles)
            if roles == {"secondaire"}:
                fil = self.par_id[x["id"]].get("filiere") or x["type"]
                par_fil[fil] = par_fil.get(fil, 0) + 1
        if not par_fil:
            return None
        detail = ", ".join(f"{k} {v}" for k, v in sorted(par_fil.items(), key=lambda t: (-t[1], t[0])))
        return (f"Prépas rangées en {', '.join(cles)} en domaine SECONDAIRE, non comptées ci-dessus, qui passent les "
                f"autres filtres : {sum(par_fil.values())} ({detail}). Pour les voir : la même recherche sans "
                "« domaines », avec intitule_contient (ex. « MP2I »).")

    def _chercher_sante(self, p: ChercherFormations, reste: str, kw: dict) -> dict:
        """Lot PASS/LAS (A3) : un PASS ou une LAS se cherche par sa voie (type) et par son option ou sa majeure, que
        l'intitulé Parcoursup ne porte pas (« Licence - Parcours d'Accès Spécifique Santé (PASS) », option à part).
        Mesure du 10/10 : « PASS option maths » rendait 0 ; « PASS » par intitulé rendait d'abord une licence STAPS
        « Passerelle ». Chaque mot du reste doit commencer un mot de l'intitulé ou de la spécialité."""
        res = bc.chercher_formations(self.base, limite=None, **kw)
        ts = termes(reste) if reste else []
        gardes = [x for x in res["resultats"] if all(any(_contient(
            normaliser(f"{self.par_id[x['id']]['intitule']} {self.par_id[x['id']].get('specialite') or ''}"),
            " ".join(lec)) for lec in terme) for terme in ts)]
        appliques = {**res["filtres_appliques"], "intitule_contient": p.intitule_contient,
                     "intitule_regle": "voie santé lue comme un type ; le reste cherché dans l'intitulé et l'option ou la "
                                       "majeure"}
        out = {"filtres_appliques": appliques, "nb_resultats": len(gardes), "tronque": len(gardes) > p.limite,
               "limite": p.limite, "ecartees_non_disponible": res["ecartees_non_disponible"],
               "resultats": gardes[:p.limite], "sources": res["sources"], "ids_tous": [x["id"] for x in gardes]}
        if res.get("ordre"):                 # B722 : l'ordre de la base, que le filtre garde ; compte sur les gardées
            out["ordre"] = bc.ordre_places(self.base, out["ids_tous"], kw["session"])[1]
        return out

    def _roles(self, fid: str, cles) -> set[str]:
        """Rôles (principal, secondaire) de la fiche dans ces domaines ; même ensemble que la requête par fiche sur
        rangement_lu qu'elle remplace (levier `rangements_par_requete` : l'ancienne requête, pour la mesure avant)."""
        if sabotage() == "rangements_par_requete":
            return {r[0] for r in self.base.con.execute(
                f"SELECT role FROM rangement_lu WHERE id = ? AND cle IN ({','.join('?' * len(cles))})", (fid, *cles))}
        par_cle = self.rangements.get(fid, {})
        return set().union(*(par_cle.get(c, set()) for c in cles))

    def _las_secondaires(self, p, kw: dict, res: dict) -> str | None:
        """Lot PASS/LAS (A4) : une LAS est une licence de sa discipline, rangée en santé en principal et dans sa
        discipline en secondaire. Mesure du 10/10 : « LAS maths à Poitiers » par `domaines` rendait 0, et la LAS de
        maths manquait aux recherches de licences de maths. Elles sont listées à part, dites LAS."""
        if (not self.metiers_v06 or not kw.get("domaines") or sabotage() == "sante_acces_ignore"
                or (p.types and not {"las", "licence"} & set(p.types))):
            return None
        autres = {k: v for k, v in kw.items() if k not in ("domaines", "tri", "types")}
        tous = bc.chercher_formations(self.base, limite=None, types=["las"], **autres)["resultats"]
        deja = {x["id"] for x in res["resultats"]}
        cles = kw["domaines"]
        trouvees = []
        for x in tous:
            if x["id"] in deja:
                continue
            roles = self._roles(x["id"], cles)
            if "secondaire" in roles and "principal" not in roles:
                trouvees.append(x)
        if not trouvees:
            return None
        lignes = [f"LAS (licences avec accès santé) rangées en {', '.join(cles)} en domaine SECONDAIRE (la licence est "
                  f"de cette discipline, l'accès santé en plus), non comptées ci-dessus : {len(trouvees)}."]
        lignes += [f"- [{x['id']}] {self._nom_liste(x['id'], x['intitule'])} | {x['etablissement']} | "
                   f"{x.get('commune') or ''}" for x in trouvees[:10]]
        if len(trouvees) > 10:
            lignes.append(f"et {len(trouvees) - 10} autres : la même recherche avec types [\"las\"] sans domaines.")
        return "\n".join(lignes)

    def _garde_intitule(self, id_: str, ts: list, enrichi: bool = False) -> bool:
        """Chaque terme du motif (sigle déplié) commence un mot de l'intitulé (T1) ; avec `enrichi`, ou un mot de
        discipline de la fiche (B72)."""
        f = self.par_id[id_]
        t = f"{f['intitule_norm']} {f['enrichi_norm']}" if enrichi and f["enrichi_norm"] else f["intitule_norm"]
        return all(any(_contient(t, " ".join(lec)) for lec in terme) for terme in ts)

    def chercher_formations(self, p: ChercherFormations, etat=None) -> Resultat:
        sante = self._texte_sante(p.intitule_contient) if p.intitule_contient and not p.filieres else None
        note_filiere = None
        if sante and not voie_sante(p.intitule_contient):
            # Une filière seule (« médecine », « sage-femme ») : la recherche d'avant, plus la phrase qui oriente vers
            # PASS et LAS (rendre les 800 fiches serait trop large ; mesure du 10/10 sur le test C1 du lot ménage).
            # Train P2 (B260) : pas quand le filtre de types écarte PASS et LAS. Test d'accès P2 du 28/10 : « pharmacie »
            # avec types ["deust"] (DEUST préparateur en pharmacie) recevait « on n'entre pas directement en pharmacie ».
            garder = not (p.types and not set(p.types) & {"pass", "las"}) or sabotage() == "note_sante_sur_types"
            sante, note_filiere = None, (sante[2] + " Pour les voir : types [\"pass\", \"las\"]." if garder else None)
        if sante and not p.types:
            p = p.model_copy(update={"types": sante[0]})
        elif sante and not set(p.types) & {"pass", "las"}:
            sante = None
        if not sante and p.intitule_contient and p.types and set(p.types) <= {"pass", "las"} and self.metiers_v06 \
                and sabotage() != "sante_acces_ignore":
            sante = (p.types, p.intitule_contient, None)        # « PASS » + « mathématiques » : l'option est hors intitulé
        lu = None if sante else self._intitule_prepa(p)
        if lu:
            demande, (p, lu) = p.intitule_contient, lu
        filieres, depliees = self._filieres(p.filieres)
        kw = dict(types=p.types, filieres=filieres, apprentissage=p.apprentissage, statut=p.statut,
                  communes=[self._commune(c) for c in p.communes] if p.communes else None,
                  departements=p.departements, regions=p.regions, pres_de=self._pres_de(p.pres_de),
                  taux_acces_min=p.taux_acces_min, taux_acces_max=p.taux_acces_max, places_min=p.places_min,
                  part_bac_techno_min=p.part_bac_techno_min, part_bac_pro_min=p.part_bac_pro_min, session=p.session,
                  tri=p.tri.model_dump() if p.tri else None)
        if getattr(p, "domaines", None):
            kw["domaines"] = p.domaines
        en_plus = {t: c for t, c in _grade_par_libelle().items() if p.types and t in p.types}    # D-R1-2
        if p.types and "cupge" in p.types and self.metiers_v06 and sabotage() != "prepa_cupge_type_stocke":
            en_plus.update(CUPGE_PAR_INTITULE)                              # B31
        if p.types and "cs" in p.types:
            en_plus.update(_cs_par_intitule())                              # M6c
        if en_plus:
            kw["types_en_plus"] = en_plus
        cs = None if p.filieres else self._cs_nomme(p.intitule_contient)   # une filière donnée n'est jamais remplacée
        if cs:
            res = bc.chercher_formations(self.base, intitule_contient=CS_INTITULE, limite=p.limite,
                                         **{**kw, "filieres": cs})
            res["filtres_appliques"] = {**res["filtres_appliques"], "intitule_contient": p.intitule_contient,
                                        "intitule_regle": CS_REGLE}
            res["filieres_depliees"] = depliees
            return self._avec_cs_voisins(self._rendu_recherche(res), p.types, p.filieres, p.intitule_contient,
                                         lambda fil: self._compter_cs(fil, kw))
        ts = termes(p.intitule_contient) if p.intitule_contient else []
        if sante:
            res = self._chercher_sante(p, sante[1], {**kw, "types": p.types})
        elif not ts or sabotage() == "intitule_sous_chaine":   # le sabotage rejoue l'étape 3 : sous-chaîne, sans sigle
            res = bc.chercher_formations(self.base, intitule_contient=p.intitule_contient, limite=p.limite, **kw)
        else:
            res = self._chercher_par_intitule(p, ts, kw)
        res["filieres_depliees"] = depliees
        if lu:
            res["filtres_appliques"] = {**res["filtres_appliques"], "intitule_demande": demande, "lu_comme": lu}
        r = self._avec_cs_voisins(self._rendu_recherche(res), p.types, p.filieres, p.intitule_contient,
                                  lambda fil: self._compter_cs(fil, kw))
        if (sante and sante[2]) or note_filiere:
            r.texte = (note_filiere or sante[2]) + "\n" + r.texte
        r.texte = self._notes_las_et_reforme(r.texte, [x["id"] for x in res["resultats"]], p.types)
        secondaires = self._prepas_secondaires(p, kw, res) or self._las_secondaires(p, kw, res)
        if secondaires:
            r.texte = r.texte.replace(self.perimetre_vide, secondaires + "\n" + self.perimetre_vide, 1) \
                if self.perimetre_vide in r.texte else r.texte + "\n" + secondaires
        ids_tous = None
        if res["nb_resultats"] > 1 and self.l4:
            ids = res.get("ids_tous")
            if ids is None:
                ids = ([x["id"] for x in bc.chercher_formations(
                    self.base, intitule_contient=p.intitule_contient, limite=None, **kw)["resultats"]]
                       if res["tronque"] else [x["id"] for x in res["resultats"]])
            self._bornes_ensemble(r, ids, res["filtres_appliques"])
            ids_tous = ids
        r = self._avec_fiches_site(r, ("L2", "L3"), types=p.types, filieres=p.filieres, intitule=p.intitule_contient,
                                   apprentissage=p.apprentissage, statut=p.statut, communes=kw["communes"],
                                   departements=p.departements, regions=p.regions, pres_de=kw["pres_de"],
                                   domaines=getattr(p, "domaines", None), limite=p.limite,
                                   chiffres=[p.taux_acces_min, p.taux_acces_max, p.places_min, p.part_bac_techno_min,
                                             p.part_bac_pro_min, p.tri])
        # V3b couche 1, C3 : fiches d'école dans leur bloc ; D4, bloc « même valeur qu'une licence » à part.
        from src.v2 import ecoles as ec
        commun = {"communes": kw["communes"], "pres_de": kw["pres_de"]}
        r = ec.bloc_ecoles(self, r, p, commun)
        # D4 aussi quand l'élève écrit « licence » sans filtre de types (C5 : « licence économie gestion Cergy »).
        if (p.types and "licence" in p.types) or (not p.types and p.intitule_contient
                                                  and re.search(r"(?i)\blicences?\b", p.intitule_contient)):
            r = ec.bloc_d4(self, r, p, commun, "licence")
        if ids_tous and res["tronque"]:
            # B589, arbitrage (c) : les fiches d'école de la recherche que la liste tronquée ne montre pas, rangées par
            # les mots du message de l'élève (ajouté à `messages_eleve` avant les outils, pipeline._repondre) et du
            # filtre d'intitulé.
            dernier = (getattr(etat, "messages_eleve", None) or [""])[-1] if etat is not None else ""
            r = ec.bloc_ecoles_de_la_liste(self, r, ids_tous, f"{dernier} {p.intitule_contient or ''}")
        return r

    # Lot Dauphine, F1 (CONCEPTION-F1.md, B329, décision de Jarvis du 30/10) : les fiches d'un site d'université qui
    # passent les mêmes filtres, rendues dans la même sortie, chacune marquée « selon l'université ». La requête
    # nationale n'est pas touchée (sa sortie est la même à l'octet). Un filtre ou un tri sur un chiffre national (taux
    # d'accès, places, parts de bacs, capacité) les écarte et le dit : elles ne publient pas ce chiffre. Levier
    # `univ_classee_sans_valeur` : elles restent listées malgré ce filtre.
    def _avec_fiches_site(self, r: Resultat, annees: tuple, *, types=None, filieres=None, intitule=None,
                          apprentissage=None, statut=None, communes=None, departements=None, regions=None, pres_de=None,
                          domaines=None, limite=20, chiffres=(), exclusifs=()) -> Resultat:
        if not self.site:
            return r
        if any(x is not None and x != [] for x in exclusifs) or filieres:
            return r                    # filtre propre aux plateformes nationales (filière, secteur, région académique)
        annees = set(annees)
        if annees == {"L2", "L3"}:
            if types and not {"licence", "autre"} & set(types):
                annees = set()
            # Licence pro à part entière (Matteo 15610, décision de Jarvis du 17/11) : ses fiches (année « LP ») ne sont
            # jointes que si le type « licence_pro » est demandé, jamais à une recherche « licence ». Levier
            # `lp_avec_licences` : jointes aussi aux licences.
            if getattr(self, "licence_pro", False) and types and "licence_pro" in types:
                annees.add("LP")
            if sabotage() == "lp_avec_licences" and (not types or "licence" in types):
                annees.add("LP")
        if not annees:
            return r
        ts = termes(intitule) if intitule else []
        centre = None
        if pres_de:
            centre = next(((c["lat"], c["lon"]) for c in [self._centre_commune(pres_de["code_insee"])] if c), None)
        gardes, alternance_inconnue = [], []
        for fid, s in sorted(self.site.items()):
            f = self.par_id.get(fid)
            if f is None or s["annee"] not in annees:
                continue
            if ts and not self._garde_intitule(fid, ts, enrichi=True):
                continue
            if domaines and s["cle"] not in domaines:
                continue
            if statut == "prive":
                continue                                            # les fiches du site sont publiques
            if communes and not set(communes) & f["codes_insee"]:
                continue
            if departements and s["departement"] not in departements:
                continue
            if regions and s["region"] not in regions:
                continue
            if centre:
                d = [bc.haversine_km(lat, lon, *centre) for lat, lon in f["coords"]]
                if not d or min(d) > pres_de["rayon_km"]:
                    continue
            # Après tous les autres filtres (C2 de la revue du 17/11 : placé avant, il perdait la commune).
            if apprentissage is not None and bool(self._apprentissage_site(fid)) != bool(apprentissage):
                # Une fiche née de SISE porte apprentissage = 0 parce que SISE ne dit rien de l'alternance (B454) : elle
                # n'est ni gardée comme en alternance ni écartée en silence ; rendue à part. Levier `alternance_sise_exclue`.
                if s.get("nature") == "sise" and sabotage() != "alternance_sise_exclue":
                    alternance_inconnue.append(f)
                continue
            gardes.append(f)
        if not gardes and not alternance_inconnue:
            return r
        if any(x is not None for x in chiffres) and sabotage() != "univ_classee_sans_valeur":
            r.texte += (f"\n{len(gardes)} formation(s) lue(s) sur le site d'une université ou recensée(s) par le ministère "
                        "(SISE) passent les autres filtres, mais "
                        "ne publient pas le chiffre demandé (taux d'accès, places, parts de bacs, capacité) : elles ne "
                        "sont pas listées.")
            r.meta["site_ecartees"] = len(gardes)
            return r
        # Libellé de la source par nature (conception V2, section 7 ; oubli constaté le 17/11) : une fiche née de SISE
        # n'est pas lue sur le site d'une université. Levier `source_site_pour_sise` : l'ancien libellé pour toutes.
        def nature(f):
            n = self.site[f["id"]].get("nature")
            return "sise" if n == "sise" and sabotage() != "source_site_pour_sise" else "site"
        lignes, rendus = [], []
        par_nature = {"site": [f for f in gardes if nature(f) == "site"], "sise": [f for f in gardes if nature(f) == "sise"]}
        if par_nature["site"]:
            g = par_nature["site"]
            lignes.append(f"Formations lues sur le site d'une université qui passent les mêmes filtres : {len(g)} "
                          "(source : le site de l'université ; ni Parcoursup ni MonMaster ne les portent ; à lire avec "
                          "lire_fiche).")
            lignes += [f"- [{f['id']}] {f['intitule']} | {f['etablissement']} | {f['commune']} (selon l'université)"
                       for f in g[:limite]]
            if len(g) > limite:
                lignes.append(f"... et {len(g) - limite} autre(s).")
            rendus += g[:limite]
        if par_nature["sise"]:
            g = par_nature["sise"]
            millesimes = ", ".join(sorted({self.site[f["id"]].get("millesime") or "?" for f in g}))
            lignes.append(f"Formations recensées par le ministère (SISE, inscrits {millesimes}) qui passent les mêmes "
                          f"filtres : {len(g)} (ni Parcoursup ni MonMaster ne les portent ; capacité et conditions "
                          "d'entrée non publiées dans les données nationales ; à lire avec lire_fiche).")
            lignes += [f"- [{f['id']}] {f['intitule']} | {f['etablissement']} | {f['commune']}" for f in g[:limite]]
            if len(g) > limite:
                lignes.append(f"... et {len(g) - limite} autre(s).")
            rendus += g[:limite]
        if alternance_inconnue:
            g = alternance_inconnue
            lignes.append(f"Formations recensées par le ministère (SISE) qui passent les autres filtres, dont l'alternance "
                          f"n'est pas renseignée par la source : {len(g)} (ni comptées en alternance, ni hors alternance).")
            lignes += [f"- [{f['id']}] {f['intitule']} | {f['etablissement']} | {f['commune']}" for f in g[:limite]]
            if len(g) > limite:
                lignes.append(f"... et {len(g) - limite} autre(s).")
            rendus += g[:limite]
            r.meta["alternance_non_renseignee"] = [f["id"] for f in g]
        # C3 de la revue du 17/11 : une recherche nationale vide disait « 0 formation(s) trouvée(s) » et « dis je n'en
        # trouve pas » avant de lister les fiches SISE ou du site. Le compte nomme ses plateformes et la consigne du vide
        # part. Levier `vide_avant_site`.
        if rendus and sabotage() != "vide_avant_site" and "\n0 formation(s) trouvée(s)" in "\n" + r.texte:
            r.texte = ("\n" + r.texte).replace("\n0 formation(s) trouvée(s)", "\n0 formation(s) trouvée(s) sur Parcoursup et "
                                                "MonMaster ; d'autres sources en donnent ci-dessous", 1)[1:]
            r.texte = r.texte.replace(self.perimetre_vide, "").replace("\n\n", "\n").rstrip("\n")
        r.texte += "\n" + "\n".join(lignes)
        r.meta["site"] = [f["id"] for f in gardes]
        r.ids = [*r.ids, *(f["id"] for f in rendus)]     # désignables : rendus par un outil
        return r

    def _apprentissage_site(self, fid: str) -> bool:
        a = self.base.con.execute("SELECT apprentissage FROM formation WHERE id = ?", (fid,)).fetchone()
        return bool(a and a[0])

    def _centre_commune(self, code_insee: str) -> dict | None:
        r = self.base.con.execute("SELECT lat, lon FROM commune WHERE code_insee = ?", (code_insee,)).fetchone()
        return {"lat": r[0], "lon": r[1]} if r and r[0] is not None else None

    def _bornes_ensemble(self, r: Resultat, ids: list[str], filtres: dict) -> None:
        """B241 : min, max et nombre de fiches renseignées de chaque champ de BORNES_RECHERCHE sur TOUTES les fiches de
        la recherche (pas seulement les listées), en une ligne et en valeurs structurées : l'ensemble (id `ens:`, clé
        `champ:min|max|n`) et les deux fiches aux bornes (leur id et leur clé, comme une valeur de fiche). Rien sous 2
        fiches renseignées. Levier `bornes_ignorees`."""
        if sabotage() == "bornes_ignorees" or len(ids) < 2:
            return
        ens = "ens:" + hashlib.sha256(json.dumps(filtres, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]
        morceaux = []
        for champ, session, lib, unite, symbole in BORNES_RECHERCHE:
            # R5 (contre-relecture de la PR A, 18/11 ; ancien, B241) : le coût annuel ne lisait que les frais de
            # scolarité. Licences de Lille : « de 4620 € à 6850 € (3 renseignées) » sur 160, alors que 111 fiches
            # publiques portent 178 € de droits d'inscription (G2 N-01). Une fiche sans frais de scolarité annuels
            # compte par ses droits d'inscription annuels ; les fourchettes de l'Onisep, sans période, restent hors du
            # compte et le libellé le dit. Levier `cout_borne_scolarite_seule`.
            lib_ens = lib
            champs = (champ,) + (("cout.droits_inscription_eur",) if champ == "cout.scolarite_annuel_eur"
                                 and sabotage() != "cout_borne_scolarite_seule" else ())
            # V3b, relecture d'affichage du 18/11 (E-02, C1 de Jarvis) : une fiche d'école n'a qu'un prix, celui de sa
            # fiche type (R1) ; la borne lisait le coût de la base (psup:35963 : 14 200 dans la borne, 9 500 sur sa
            # ligne). Son prix annuel d'école compte ; une école sans prix annuel (fourchette du cursus, non publié) sort
            # du compte, et la phrase dit combien. Levier `borne_cout_base` : la borne d'avant.
            ecoles_prix = champ == "cout.scolarite_annuel_eur" and sabotage() != "borne_cout_base"
            if ecoles_prix:
                champs = champs + ("ecole_prix",)
            lus = []
            for i in range(0, len(ids), 900):
                lot = ids[i:i + 900]
                lus += self.base.con.execute(
                    f"SELECT id, valeur_num, source_id, champ FROM valeur WHERE champ IN ({','.join('?' * len(champs))}) "
                    f"AND statut = 'disponible' AND valeur_num IS NOT NULL AND (? IS NULL OR session = ?) "
                    f"AND id IN ({','.join('?' * len(lot))})",
                    (*champs, session, session, *lot)).fetchall()
            hors_ecoles = 0
            if len(champs) > 1:
                par_id: dict[str, tuple] = {}
                # Le prix de l'école passe avant les frais de scolarité, qui passent avant les droits d'inscription.
                rang = {"ecole_prix": 0, champ: 1}
                for x in lus:
                    if x[0] not in par_id or rang.get(x[3], 2) < rang.get(par_id[x[0]][3], 2):
                        par_id[x[0]] = x
                if ecoles_prix:
                    ecoles = [i for i in ids if i in getattr(self, "ecole_val", {})]
                    for i in ecoles:
                        if i in par_id and par_id[i][3] != "ecole_prix":
                            del par_id[i]          # R1 : jamais le coût de la base pour une école
                    hors_ecoles = sum(1 for i in ecoles if i not in par_id)
                lus = list(par_id.values())
                lib_ens = "coût annuel (frais de scolarité, ou à défaut droits d'inscription ; fourchettes sans " \
                          "période non comptées" + (" ; pour une école, son prix moyen par an" if ecoles_prix else "") + ")"
            if len({x[0] for x in lus}) < 2:
                continue
            bas, haut = min(lus, key=lambda x: (x[1], x[0])), max(lus, key=lambda x: (x[1], x[0]))
            n = len({x[0] for x in lus})
            portee = f"ensemble : sur les {len(ids)} formations de cette recherche, {n} renseignées"
            hors = (f" ; {hors_ecoles} école{'s' if hors_ecoles > 1 else ''} sans prix annuel publié (fourchette du "
                    f"cursus ou non publié), hors du compte" if hors_ecoles else "")
            if ecoles_prix and sabotage() != "borne_privees_muettes":
                # Contre-relecture du 19/11 (F-25, S-01, S-09 ; E-15 et E-20 du 18/11) : licences de Lyon, « de 178 € à
                # 178 € (64 renseignées) » sur 122, dont des licences privées (Institut catholique, Ircom) sans coût
                # publié : la borne se lisait comme le coût de toute licence. Les fiches privées sans coût sont
                # comptées et dites hors du compte. Levier `borne_privees_muettes`.
                vus = {x[0] for x in lus}
                # B704 (24/11, BTS SIO : 409 = 130 renseignées + 244 privées + 35 publiques que la phrase taisait) : les
                # publiques sans coût renseigné sont comptées aussi, hors des écoles déjà dites. Levier `publiques_muettes`.
                # Le même compte a montré (30/11, dn_made + dna + ecole_art : 57 + 5 + 60 + 306 = 428 pour 423) qu'une
                # école sans prix annuel, déjà dite, était aussi comptée parmi les privées : elle ne l'est plus. Levier
                # `ecoles_comptees_deux_fois` : le compte des privées d'avant.
                ecoles_dites = set(getattr(self, "ecole_val", {})) if hors_ecoles else set()
                double = sabotage() == "ecoles_comptees_deux_fois"
                privees = publiques = 0
                for k in range(0, len(ids), 900):
                    lot = [i for i in ids[k:k + 900] if i not in vus]
                    if lot:
                        for i, st in self.base.con.execute(
                                f"SELECT id, statut FROM formation WHERE id IN ({','.join('?' * len(lot))})", lot):
                            if i in ecoles_dites and not double:
                                continue
                            if (st or "").startswith("Priv"):
                                privees += 1
                            elif st == "Public" and i not in ecoles_dites:
                                publiques += 1
                if privees:
                    hors += (f" ; {privees} formation{'s' if privees > 1 else ''} privée{'s' if privees > 1 else ''} "
                             f"sans coût publié, hors du compte : ces montants ne sont pas leur coût")
                if publiques and sabotage() != "publiques_muettes":
                    hors += (f" ; {publiques} formation{'s' if publiques > 1 else ''} publique{'s' if publiques > 1 else ''}"
                             f" sans coût renseigné, hors du compte")
            morceaux.append(f"{lib_ens} de {_fr(bas[1])} {symbole} [{bas[0]}]{self._marque_borne(bas[0])} à "
                            f"{_fr(haut[1])} {symbole} [{haut[0]}]{self._marque_borne(haut[0])} ({n} renseignées{hors})")
            cle = champ if session is None else f"{champ}@{session}"
            for borne, x in (("min", bas), ("max", haut)):
                libelle = f"{lib[0].upper()}{lib[1:]}, {'minimum' if borne == 'min' else 'maximum'} sur les {len(ids)} formations de cette recherche"
                r.valeurs.append({"valeur": float(x[1]), "unite": unite, "id": ens, "cle": f"{cle}:{borne}",
                                  "source_id": x[2], "portee": portee, "libelle": libelle})
                cle_fiche = x[3] if session is None else f"{x[3]}@{session}"     # R5 : le champ lu pour cette fiche
                r.valeurs.append({"valeur": float(x[1]), "unite": unite, "id": x[0], "cle": cle_fiche,
                                  "source_id": x[2], "portee": None,
                                  "libelle": (self.libelles.get(x[3]) if x[3] != champ else None)
                                  or f"{lib[0].upper()}{lib[1:]}"})
            r.valeurs.append({"valeur": float(n), "unite": "effectif", "id": ens, "cle": f"{cle}:n",
                              "source_id": None, "portee": portee, "libelle": f"Formations renseignées pour {lib}"})
        if morceaux:
            r.texte += (f"\nSur les {len(ids)} formations de cette recherche (toutes, pas seulement celles listées) : "
                        + " ; ".join(morceaux) + ". Une fourchette ou un « au mieux » se lit ici, pas sur les fiches listées.")
            r.meta["bornes"] = ens

    def _compter_cs(self, filiere: str, kw: dict) -> int:
        """B26, M3 : fiches CS de cette filière qui passent les autres filtres de la recherche (types, filières, tri et
        domaines mis à part)."""
        autres = {k: v for k, v in kw.items() if k not in ("types", "filieres", "tri", "domaines")}
        autres["types_en_plus"] = {**(autres.get("types_en_plus") or {}), **_cs_par_intitule()}     # M6c
        return bc.chercher_formations(self.base, types=["cs"], filieres=[filiere], limite=1, **autres)["nb_resultats"]

    def _avec_cs_voisins(self, r: Resultat, types, filieres, texte, compter) -> Resultat:
        """B26, M3 (go de Matteo 11929, condition a de Jarvis) : une recherche typée sans « cs » qui nomme la filière
        d'un CS (filière demandée, ou tous ses mots dans le texte cherché) dit combien de fiches CS de cette filière
        passent ses autres filtres. Le compte est un compte de fiches, pas de lycées (B25). Mesure du 08/10 : la
        recherche de D2 (P3 M2.1) était en « bts » et rendait 0 sans dire que 39 CS portent cette filière. Rien si le
        compte est nul, et rien hors de la v2i."""
        if not self.metiers_v06 or not types or "cs" in types or sabotage() == "cs_voisin_tu":
            return r
        mots = set(normaliser(texte or "").split())
        apres = sabotage() == "cs_voisin_apres"
        lignes = []
        for fil, mf in self.filieres_cs.items():
            if fil in (filieres or []) or (mf and mf <= mots):
                n = compter(fil)
                if n:
                    lignes.append(f"Certificats de spécialisation : {n} fiche(s) de la filière « {fil} » passent les "
                                  "autres filtres de cette recherche (formations Parcoursup, voies scolaire et "
                                  "apprentissage confondues, ce ne sont pas des lycées) ; leur type est « cs », que ce "
                                  "filtre de types exclut." + ("" if apres else " Pour les voir : la même recherche avec "
                                                                                'types: ["cs"].'))
        if not lignes:
            return r
        # Lot ménage, M3 (go de Matteo 11956) : sur un résultat vide, la ligne passe avant la consigne d'élargir. Mesure
        # du 09/10 (MESURE-t3-b33-b34-m3.md) : au témoin de prod « Il y a un BTS en services numériques aux
        # organisations ? », la ligne venait après « Élargis ou reformule » et le modèle a élargi vers le BTS SIO.
        if self.perimetre_vide in r.texte and not apres:
            r.texte = r.texte.replace(self.perimetre_vide, "\n".join(lignes) + "\n" + self.perimetre_vide, 1)
        else:
            r.texte = "\n".join([r.texte, *lignes])
        r.meta["cs_voisins"] = len(lignes)
        return r

    def _cs_nomme(self, intitule: str | None) -> list[str] | None:
        """Suite du rebanc B16 (Matteo 11894, CRITERE-suite-rebanc.md, B.2) : un intitulé qui nomme un certificat de
        spécialisation (même règle que `metiers`, B.1) devient la filière exacte de ce CS, lue dans la base par les liens
        `releve_de` des lignes C1 et C2 de `correspondance_for_lot4.csv`. Mesure du rebanc du 08/10 : le pré-filtre par
        mot (« certificat », 125 fiches, plafond 50) ne gardait aucune des 43 CS cybersécurité (T101), ni des 39 CS
        services numériques aux organisations (T140). None sinon, et la recherche est celle d'avant."""
        from src.v2 import metiers as mt
        if not intitule or sabotage() == "cs_intitule_prefiltre":
            return None
        try:
            demande = mt.cs_demande(self.base.con, intitule)
        except bc.FiltreInvalide:
            return None
        if not demande:
            return None
        return [r[0] for r in self.base.con.execute(
            f"SELECT DISTINCT f.filiere FROM lien_lu l JOIN formation f ON f.id = l.de WHERE l.nature = 'releve_de' "
            f"AND l.vers IN ({','.join('?' * len(demande[0]))}) ORDER BY f.filiere", demande[0])]

    def _chercher_par_intitule(self, p: ChercherFormations, ts: list, kw: dict) -> dict:
        """`intitule_contient` lu par mots (T1) : la base filtre d'abord par sous-chaîne sur le mot le plus long de
        chaque lecture du terme le plus distinctif (sur-ensemble), puis chaque terme doit commencer un mot de
        l'intitulé.

        B24, lot ménage (go de Matteo 11950) : le pré-filtre n'a plus de plafond. Plafonné à 50, il faussait 22 comptes
        sur les 277 recherches archivées par intitulé, dont 4 faux zéros (« Services numériques aux organisations » 0
        pour 39), sans jamais le dire (docs/couverture/menage/mesures/effet_b24_1de4.json). Levier
        `prefiltre_plafonne`."""
        terme = min(ts, key=len)                                   # le terme qui a le moins de lectures
        plafond = bc.LIMITE_MAX if sabotage() == "prefiltre_plafonne" else None
        brut = []
        for lec in terme:
            mot = max(lec, key=len)
            r = bc.chercher_formations(self.base, intitule_contient=mot, limite=plafond, **kw)
            brut += [x for x in r["resultats"] if x["id"] not in {y["id"] for y in brut}]
            ecartees = r["ecartees_non_disponible"]
            appliques, sources = r["filtres_appliques"], r["sources"]
        gardes = [x for x in brut if self._garde_intitule(x["id"], ts)]
        regle = "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"
        enrichies = self._enrichir_recherche(terme, ts, brut, plafond, kw)
        if enrichies is not None:
            gardes, sources_en_plus, ecartees_en_plus = enrichies
            sources = {**sources, **sources_en_plus}
            ecartees += ecartees_en_plus
            # Décision de Matteo 12227 : les mots de discipline sont internes, jamais affichés à l'élève ; la règle ne
            # nomme donc pas leur source (elle reste dans enrichissement_recherche.json).
            regle += " ; ou le nom de la discipline du diplôme, rangé après les correspondances littérales"
        elif len(terme) > 1:   # plusieurs appels : on rétablit l'ordre de la base
            if kw.get("pres_de"):
                gardes.sort(key=lambda x: (x.get("distance_km") is None, x.get("distance_km") or 0, x["id"]))
            elif not kw.get("tri"):
                ordre = bc.ordre_places(self.base, [x["id"] for x in gardes], kw["session"])
                gardes.sort(key=lambda x: ordre[0][x["id"]] if ordre else x["id"])     # B722 : la clé de la base
        appliques = {**appliques, "intitule_contient": p.intitule_contient, "intitule_regle": regle}
        res = {"filtres_appliques": appliques, "nb_resultats": len(gardes), "tronque": len(gardes) > p.limite,
               "limite": p.limite, "ecartees_non_disponible": ecartees, "resultats": gardes[:p.limite],
               "sources": sources, "ids_tous": [x["id"] for x in gardes]}
        if not kw.get("tri") and not kw.get("pres_de"):
            ordre = bc.ordre_places(self.base, res["ids_tous"], kw["session"])
            if ordre:
                res["ordre"] = ordre[1]
        if kw.get("domaines"):
            par = {}
            for x in gardes:
                par[x["type"]] = par.get(x["type"], 0) + 1
            res["par_type"] = dict(sorted(par.items(), key=lambda t: (-t[1], t[0])))
        return res

    def _enrichir_recherche(self, terme: list, ts: list, brut: list, plafond, kw: dict) -> tuple | None:
        """B72 (ordre 2026-10-13-0836, go de Jarvis) : les fiches dont un mot de discipline répond au terme distinctif
        sont demandées à la base par leur intitulé exact (même filtres), puis gardées si chaque terme commence un mot de
        l'intitulé ou des mots de discipline. Rend None quand cela n'ajoute aucune fiche : la recherche reste alors celle
        d'avant, à l'octet. À rang égal, une correspondance littérale passe avant une correspondance par ces mots
        (phase 1, section 4 : seule la limite de résultats faisait perdre la licence de préparation psup:4591). Leviers
        `enrichissement_ignore`, `litteral_apres`."""
        if sabotage() == "enrichissement_ignore":
            return None
        lectures = [" ".join(lec) for lec in terme]
        intitules = sorted({f["intitule"] for f in self.index
                            if f["enrichi_norm"] and any(_contient(f["enrichi_norm"], lec) for lec in lectures)})
        if not intitules:
            return None
        vus, en_plus, sources, ecartees = {x["id"] for x in brut}, [], {}, 0
        for intitule in intitules:
            r = bc.chercher_formations(self.base, intitule_contient=intitule, limite=plafond, **kw)
            sources.update(r["sources"])
            ecartees += r["ecartees_non_disponible"]
            for x in r["resultats"]:
                if x["id"] not in vus:
                    vus.add(x["id"])
                    en_plus.append(x)
        gardes = [x for x in brut + en_plus if self._garde_intitule(x["id"], ts, enrichi=True)]
        litteraux = {x["id"] for x in gardes if self._garde_intitule(x["id"], ts)}
        if len(litteraux) == len(gardes):
            return None

        def rang(x) -> int:
            return 0 if x["id"] in litteraux or sabotage() == "litteral_apres" else 1
        if kw.get("pres_de"):
            gardes.sort(key=lambda x: (x.get("distance_km") is None, x.get("distance_km") or 0, rang(x), x["id"]))
        elif kw.get("tri"):
            gardes.sort(key=rang)          # stable : l'ordre de la base dans chaque bloc
        else:
            # B722 : dans chaque bloc, la clé de la base (places décroissantes, puis id) ; l'id seul sous `ordre_par_id`.
            ordre = bc.ordre_places(self.base, [x["id"] for x in gardes], kw["session"])
            gardes.sort(key=lambda x: (rang(x), ordre[0][x["id"]] if ordre else x["id"]))
        return gardes, sources, ecartees

    def chercher_masters(self, p: ChercherMasters, etat=None) -> Resultat:
        kw = {"domaines": p.domaines} if getattr(p, "domaines", None) else {}
        res = bc.chercher_masters(
            self.base, mention_contient=p.mention_contient, secteurs=p.secteurs,
            regions_academiques=p.regions_academiques, departements=p.departements, pres_de=self._pres_de(p.pres_de),
            alternance=p.alternance, capacite_min=p.capacite_min, tri=p.tri.model_dump() if p.tri else None,
            limite=p.limite, **kw)
        r = self._rendu_recherche(res)
        if self.fil:
            # C4 : la mention d'un master rendu est une suite adossée (contrat du cerveau, section F2).
            r.meta["mentions_master"] = sorted({self.mention_de[i] for i in r.ids if i in self.mention_de})
        pres = self._pres_de(p.pres_de)
        r = self._avec_fiches_site(r, ("M1", "M2"), intitule=p.mention_contient, apprentissage=p.alternance,
                                   departements=p.departements, pres_de=pres, domaines=getattr(p, "domaines", None),
                                   limite=p.limite, chiffres=[p.capacite_min, p.tri],
                                   exclusifs=[p.secteurs, p.regions_academiques])
        from src.v2 import ecoles as ec                 # V3b couche 1, C3 : D4, bloc « même valeur qu'un master »
        return ec.bloc_d4(self, r, p, {"communes": None, "pres_de": pres}, "master")

    def _sante(self, fid: str | None, mention: str | None, etat=None, profil: bool = False) -> Resultat | None:
        """Lot PASS/LAS (D2, Matteo 12041) : la chaîne d'un PASS ou d'une LAS (src/v2/sante.py), rendue par `suites` et
        par le refus de `metiers`, par la même fonction. None si la demande n'est pas un PASS ou une LAS (v2i seulement).
        Mesure du 10/10 (test d'accès, acces_pass_las_2dfc1f78.json) : « PASS », « LAS » et leurs noms recevaient le
        refus générique ou « mention inconnue » ; par la fiche, « aucune suite connue »."""
        from src.v2 import sante as st
        if not self.metiers_v06:
            return None
        niveau = getattr(getattr(etat, "profil", None), "niveau_actuel", None)
        if fid:
            fid = fid.strip("[] ")
            f = self.par_id.get(fid)
            if not st.est_pass_las(f):
                return None
            # R3 (G3-02) : l'en-tête de la chaîne dit la LAS comme les listes (« [psup:27512] Licence - Portail Chimie
            # (majeure Chimie) » sans « LAS »).
            nom = None if sabotage() == "las_a_mi_chemin" else self._designation(fid, f["intitule"])
            texte, meta, valeurs = st.chaine(fid, f, con=self.base.con, niveau=niveau, profil=profil, nom=nom)
        else:
            voie = st.voie_demandee(mention)
            if not voie:
                return None
            texte, meta, valeurs = st.chaine(voie=voie, niveau=niveau, profil=profil)
        return Resultat(texte=texte, valeurs=valeurs, meta=meta)

    def _prepa(self, fid: str | None, mention: str | None, concours: str | None = None) -> Resultat | None:
        """Lot prépas (D2, Matteo 11993) : la chaîne d'une prépa (src/v2/prepas.py), rendue par `suites` et par le refus
        de `metiers` sur une prépa, par la même fonction. None si la demande n'est pas une prépa (v2i seulement)."""
        from src.v2 import prepas as pp
        if not self.metiers_v06:
            return None
        if fid:
            fid = fid.strip("[] ")
            f = self.par_id.get(fid)
            if not pp.est_prepa(f):
                return None
            voie = (f["filiere"] if f["type"] == "cpge" and f["filiere"] in pp.CHAINE["arrete"]["voies"]
                    else "CPGE" if f["type"] == "cpge" else "CUPGE")
            texte, meta, valeurs = pp.chaine(voie, fid, f, concours, commerce=self._commerce_prepa())
        else:
            voie = pp.voie_demandee(mention)
            if not voie:
                return None
            texte, meta, valeurs = pp.chaine(voie, concours=concours, commerce=self._commerce_prepa())
        return Resultat(texte=texte, valeurs=valeurs, meta=meta)

    def _commerce_prepa(self) -> dict | None:
        """Lot A : les nœuds de concours et l'index des places de la couche 1 pour la chaîne de commerce, None sans
        elle (`ecoles.commerce_prepa`)."""
        from src.v2 import ecoles as ec
        return ec.commerce_prepa(self) if hasattr(self, "ecole_val") else None

    def _chaine_l4(self, fid: str | None) -> Resultat | None:
        """B220 (train P2) : la chaîne de procédure d'une fiche du lot L4 (src/v2/chaines_l4.py), rendue par `suites` et
        par `metiers`. None si la fiche n'en a pas, ou hors de la v2s."""
        from src.v2 import chaines_l4 as cl
        if not self.l4 or not fid:
            return None
        f = self.par_id.get(fid.strip("[] "))
        cle = cl.cle_de_fiche(f)
        if cle is None:
            return None
        texte, meta, valeurs = cl.chaine(cle, f"[{f['id']}] {f['intitule']}", fiche=f)
        return Resultat(texte=texte, valeurs=valeurs, meta=meta)

    @staticmethod
    def _avec_chaine(r: Resultat, chaine: Resultat | None) -> Resultat:
        """B220 : la chaîne ajoutée après la sortie de l'outil, ses enregistrements citables joints."""
        if chaine is None:
            return r
        r.texte += "\n\n" + chaine.texte
        r.meta = {**r.meta, "enregistrements": {**(r.meta.get("enregistrements") or {}),
                                                **chaine.meta["enregistrements"]}, "chaine_l4": chaine.meta["chaine_l4"]}
        return r

    def suites(self, p: Suites, etat=None) -> Resultat:
        """Mentions de master compatibles avec une mention de licence (annexe de l'arrêté du 29/06/2026), lues dans
        la vue lien_lu (liens exact_code ou valide d'une source ouverte, contrat débouchés 17.6). Une prépa : sa chaîne
        (lot prépas)."""
        if bool(p.mention) != bool(p.id):
            sante = self._sante(p.id, p.mention, etat, getattr(p, "profil_sante", False))
            if sante is not None:
                return sante
            prepa = self._prepa(p.id, p.mention, getattr(p, "concours", None))
            if prepa is not None:
                return prepa
        # B220 : une formation du lot L4 n'a pas de suite dans l'annexe des masters, sa chaîne la remplace ; une licence
        # de droit garde ses suites, la chaîne du droit (avocat, magistrat) s'y ajoute.
        chaine = self._chaine_l4(p.id) if p.id and not p.mention else None
        if chaine is None and p.mention and not p.id and norme_libelle(p.mention) == "DROIT" and self.l4 \
                and sabotage() != "chaines_l4_ignorees":
            from src.v2 import chaines_l4 as cl
            texte, meta, valeurs = cl.chaine("droit", "licence Droit")
            chaine = Resultat(texte=texte, valeurs=valeurs, meta=meta)
        if chaine is not None and chaine.meta["chaine_l4"] != "droit":
            return chaine
        if getattr(p, "concours", None):
            from src.v2 import prepas as pp
            raise bc.FiltreInvalide(f"« concours » ne s'emploie que pour une prépa ({pp.couvertes()})")
        if bool(p.mention) == bool(p.id):
            raise bc.FiltreInvalide("donne soit « mention » (mention de licence), soit « id » (fiche de licence)")
        con = self.base.con
        couvertes = {r[0]: r[1] for r in con.execute(
            "SELECT DISTINCT de, libelle_de FROM lien_lu WHERE nature = 'compatible_reglementaire'")}
        if p.id:
            fid = p.id.strip("[] ")
            if fid not in self.par_id:
                raise bc.FiltreInvalide(f"formation {fid!r} inconnue")
            licences = [r[0] for r in con.execute(
                "SELECT vers FROM lien_lu WHERE de = ? AND nature = 'releve_de' AND type_vers = 'diplome_national' "
                "AND vers LIKE 'dn:licence:%' ORDER BY regle_id, vers", (fid,))]   # mention propre, puis seconde
            # R3 : l'en-tête de suites dit la LAS comme les listes (G3-02 : « (majeure ...) » sans « LAS »).
            quoi = f"[{fid}] " + (self.par_id[fid]["intitule"] if sabotage() == "las_a_mi_chemin"
                                  else self._designation(fid, self.par_id[fid]["intitule"]))
            site = self._suites_site(fid)
        else:
            site = None
            cle = f"dn:licence:{norme_libelle(p.mention)}"
            if cle not in couvertes:
                proches = difflib.get_close_matches(norme_libelle(p.mention), [k.split(":", 2)[2] for k in couvertes],
                                                    n=5, cutoff=0.5)
                noms = [couvertes[f"dn:licence:{x}"] for x in proches]
                raise bc.FiltreInvalide(f"mention de licence {p.mention!r} sans suite connue dans ma base ; mentions "
                                        f"proches couvertes : {noms or sorted(couvertes.values())}")
            licences, quoi = [cle], f"licence {couvertes[cle]}"
        sans_mention = not licences
        licences = [x for x in licences if x in couvertes]
        if not licences:
            if site is not None:
                return site
            onisep = self._suites_onisep(fid, quoi, licence_non_reliee=not sans_mention) if p.id else None
            if onisep is not None:
                return onisep
            if sans_mention and p.id and self.par_id[fid].get("type") == "autre":
                # B326 (lot Dauphine, témoin B324 du 30/10) : une fiche rattachée à aucune mention nationale de licence
                # (« formation valant grade de licence », type autre) recevait la raison des licences non reliées, fausse
                # pour elle : psup:25821 est rangée en informatique. Seulement le type « autre » : un master ou une
                # licence garde la raison d'avant (test_v2_fil, test_suites_d_une_fiche_suit_ses_mentions_rendues).
                lib = self.par_id[fid].get("type_libelle") or (self.par_id[fid].get("type")
                                                               if sabotage() == "jargon_moteur_avant" else None)
                lib = f" ({lib})" if lib else ""     # M19 : jamais « (autre) », le code de type brut
                return Resultat(texte=f"{quoi} : aucune suite connue dans ma base. Cette formation{lib} ne relève "
                                      "d'aucune mention nationale de licence : elle n'est pas dans la liste officielle "
                                      "2026 des suites, qui part des mentions nationales.",
                                meta={"nb": 0, "mentions_master": [], "raison": "sans_mention_nationale"})
            return Resultat(texte=self._sans_suite(fid if p.id else None, quoi, len(couvertes)),
                            meta={"nb": 0, "mentions_master": []})
        lignes, mentions = [], []
        for lic in licences:
            # Masters de la base par mention : toutes les fiches MonMaster, mention normée comme pour les liens du fil
            # (F1, mention_master_annexe_2026), et pas seulement les 180 reliées au fil : sinon « aucun master
            # Informatique » serait faux (constaté au premier essai, 04/10).
            compat = [(m, self._masters_de_mention(m)) for (m,) in con.execute(
                "SELECT libelle_vers FROM lien_lu WHERE de = ? AND nature = 'compatible_reglementaire'", (lic,))]
            compat = sorted(compat, key=lambda r: (-r[1], r[0]))
            lignes.append(f"Licence {couvertes[lic]} : {len(compat)} mentions de master compatibles.")
            lignes += [f"- {m} : " + (f"{n} master{'s' if n > 1 else ''} de cette mention dans ma base" if n
                                      else "aucun master de cette mention dans ma base") for m, n in compat]
            mentions += [m for m, _ in compat]
        src = con.execute("SELECT libelle, url FROM source WHERE source_id = 'annexe_compat_licence_master_2026'").fetchone()
        texte = "\n".join([f"Suites officielles de {quoi}.",
                           "Libellé à reprendre pour chaque suite : « " + LIBELLE_SUITE.format(
                               licence="[mention de licence]", master="[mention de master]") + " »",
                           *lignes, f"Source : {src[0]}, {src[1]}" if src else ""]).strip()
        officiel = self._avec_chaine(Resultat(texte=texte, meta={"nb": len(set(mentions)), "mentions_master": sorted(set(mentions)),
                                                                 "licences": [couvertes[x] for x in licences]}), chaine)
        if site is not None:
            officiel.texte += "\n\n" + site.texte
            officiel.ids = [*officiel.ids, *site.ids]
            officiel.meta = {**officiel.meta, "suites_site": site.meta}
        return officiel

    def _masters_de_mention(self, mention: str) -> int:
        """Masters de la base qui portent une mention de l'annexe : égalité du libellé normé, sinon au pluriel près (M11,
        G8-05 : « aucun master MEEF pratique et ingénierie » quand la base en a 56 au pluriel)."""
        n = self.masters_par_mention.get(norme_libelle(mention), 0)
        if n or sabotage() == "mention_master_exacte":
            return n
        return self.masters_par_mention_sp.get(_sans_pluriel(norme_libelle(mention)), 0)

    def _suites_onisep(self, fid: str, quoi: str, licence_non_reliee: bool = False) -> Resultat | None:
        """M11 (relecture de la prod, contrat de `suites` étendu par Jarvis le 17/11, délégation de Matteo) : une fiche
        hors de l'annexe des licences reçoit les poursuites d'études que l'Onisep cite après son diplôme, les mêmes que
        `lire_fiche` (src/v2/poursuites.py, même attribution, même réserve). Mesure du 17/11 sur la base servie
        (relecture-prod/M11.md) : 26 469 fiches recevaient « aucune suite connue », dont 11 004 à qui `lire_fiche` donnait
        des poursuites Onisep. None sans poursuite."""
        from src.collect.graphe_debouches import LICENCES_EXPOSEES, STATUTS_EXPOSES
        from src.v2 import poursuites as po
        if sabotage() == "suites_sans_onisep":
            return None
        ps = po.lire(self.base.con, fid, STATUTS_EXPOSES, LICENCES_EXPOSEES)
        if not ps:
            return None
        sources: list[str] = []
        hors = ("sa mention de licence n'y est pas reliée dans ma base" if licence_non_reliee
                else "cette fiche n'en fait pas partie")
        lignes = [f"Suites de {quoi}. La liste officielle 2026 des suites relie des mentions nationales de licence à des "
                  f"masters, {hors} ; voici les poursuites que l'Onisep cite après son diplôme.",
                  *po.rendre(ps, True, self.formats._renvoi(sources, po.SOURCE)), self.formats._legende(sources)]
        return Resultat(texte="\n".join(lignes),
                        meta={"nb": len(ps), "mentions_master": [], "poursuites_onisep": [x["vers"] for x in ps]})

    def _sans_suite(self, fid: str | None, quoi: str, nb_licences: int) -> str:
        """M11 : ce que `suites` couvre, dit à partir de la base, au lieu de la phrase figée d'avant (« seules les licences
        rangées en maths, en informatique ou en économie et gestion »), périmée depuis les lots de domaines : 26 469
        fiches la recevaient (relecture-prod/M11.md). Le levier `suites_sans_onisep` rend la phrase d'avant."""
        if sabotage() == "suites_sans_onisep":
            return (f"{quoi} : aucune suite connue dans ma base (seules les licences rangées en maths, en informatique "
                    "ou en économie et gestion sont reliées à la liste officielle 2026).")
        onisep = " ; l'Onisep ne cite aucune poursuite d'études après ce diplôme dans ma base" if self.poursuites_en_base else ""
        if fid and self.par_id[fid].get("espace") == "mm":
            return (f"{quoi} : aucune suite connue dans ma base. C'est un master : la liste officielle 2026 des suites "
                    f"part d'une mention nationale de licence vers les masters{onisep}.")
        return (f"{quoi} : aucune suite connue dans ma base. Dans ma base, la liste officielle 2026 des suites relie "
                f"{nb_licences} mentions nationales de licence à des masters, et cette fiche n'est rattachée à aucune "
                f"d'elles{onisep}.")

    # Lot Dauphine (B322, contrat docs/universites/dauphine/lot/CONTRAT-lot-dauphine.md, 3.4 et 4) : poursuites lues sur
    # le site de l'université (nature poursuite_site), par année, chacune avec sa page. Lues dans `lien` et non dans
    # `lien_lu` : cette vue est celle du fil des maths et ne garde que ses natures nationales.
    ANNEES_SITE = {2: "2e année de licence", 3: "3e année de licence", 4: "1re année de master", 5: "2e année de master"}

    def _suites_site(self, fid: str, profondeur: int = 4) -> Resultat | None:
        from src.collect.graphe_debouches import LICENCES_EXPOSEES, STATUTS_EXPOSES
        con = self.base.con
        q = (f"SELECT l.vers, l.ordre, f.intitule, f.etablissement, s.url FROM lien l JOIN formation f ON f.id = l.vers "
             f"JOIN source s ON s.source_id = l.source_id WHERE l.de = ? AND l.nature = 'poursuite_site' "
             f"AND l.statut IN ({', '.join('?' * len(STATUTS_EXPOSES))}) "
             f"AND s.licence_statut IN ({', '.join('?' * len(LICENCES_EXPOSEES))})")
        vus, front, par_annee, pages = {fid}, [fid], {}, set()
        etab = None
        for _ in range(profondeur):
            suivant = []
            for de in front:
                for vers, ordre, intitule, etablissement, url in con.execute(q, (de, *STATUTS_EXPOSES, *LICENCES_EXPOSEES)):
                    pages.add(url)
                    etab = etab or etablissement
                    if vers in vus:
                        continue
                    vus.add(vers)
                    suivant.append(vers)
                    par_annee.setdefault(ordre, []).append((vers, intitule))
            front = suivant
        if not par_annee:
            return None
        ordres = sorted(par_annee, key=lambda o: (o is None, o))
        if sabotage() == "ordre_perdu":
            ordres = list(reversed(ordres))
        # Matteo 13863 : « selon l'université » attribue la source (officielle, au sens de la source), ce n'est pas une
        # réserve.
        lignes = [f"Suites selon {etab} : poursuites que l'université indique sur son site (pages « poursuite "
                  "d'études » lues le 22/10/2026). La liste nationale des compatibilités licence-master est un autre "
                  "texte ; aucune suite n'est une garantie d'admission."]
        for o in ordres:
            nom = self.ANNEES_SITE.get(o, "autre suite")
            lignes.append(f"{nom} : " + " ; ".join(f"[{v}] {i}" for v, i in sorted(par_annee[o], key=lambda x: x[1])))
        lignes.append("Pages : " + " ; ".join(sorted(pages)))
        return Resultat(texte="\n".join(lignes), ids=[v for o in ordres for v, _ in sorted(par_annee[o], key=lambda x: x[1])],
                        meta={
            "nb": sum(len(v) for v in par_annee.values()), "suites_site": True, "selon": etab,
            "par_annee": {self.ANNEES_SITE.get(o, "autre"): [v for v, _ in sorted(par_annee[o], key=lambda x: x[1])]
                          for o in ordres}})

    def metiers(self, p: Metiers, etat=None) -> Resultat:
        """Contrat Métiers 6 : une seule entrée ; lecture des vues métiers (liens relus, sources ouvertes)."""
        from src.v2 import metiers as mt
        if sum(bool(x) for x in (p.id, p.mention, p.metier)) != 1:
            raise bc.FiltreInvalide("donne soit « id » (fiche), soit « mention » (niveau et mention), soit « metier »")
        if getattr(p, "famille", None) and p.metier:
            raise bc.FiltreInvalide("« famille » s'emploie avec la mention ou la fiche d'une licence, pas avec un métier")
        con = self.base.con
        if getattr(self, "metiers_v06", False):           # v2i (contrat Métiers v0.6, section 2)
            if not p.metier and sabotage() != "prepa_metiers":
                # Lot prépas (D3, Matteo 11998 : la garantie « aucun métier pour une prépa » est à l'étage outil) : une
                # prépa, par sa fiche ou par son nom, reçoit la phrase fixe et sa chaîne, jamais une liste de métiers.
                # Mesure du 09/10 (prepas/mesures/reference_q8.json) : à « Quels métiers avec une prépa MPSI ? », 92
                # appels à metiers et 0 à suites sur 18 tours ; le refus générique ne disait rien de la suite.
                prepa = self._prepa(p.id, p.mention)
                if prepa is not None:
                    return prepa
            if not p.metier:
                # Lot PASS/LAS (K-outil-1) : un PASS ou une LAS reçoit la phrase fixe et sa chaîne, jamais une liste de
                # métiers ; les métiers ne viennent qu'au bout, par la filière et son diplôme d'État.
                sante = self._sante(p.id, p.mention, etat)
                if sante is not None:
                    return sante
            if p.metier:
                from src.v2 import sante as st
                m = st.metier_mmopk(p.metier)
                if m is not None and sabotage() != "sante_acces_ignore":
                    # Lot PASS/LAS (D3, A6) : les 5 professions au bout des filières MMOPK, lues à l'envers.
                    niveau = getattr(getattr(etat, "profil", None), "niveau_actuel", None)
                    texte, meta, valeurs = st.vers_voie(m, niveau)
                    return Resultat(texte=texte, valeurs=valeurs, meta=meta)
                niveau = getattr(getattr(etat, "profil", None), "niveau_actuel", None)
                texte, meta, valeurs = mt.vers_parcours_v06(con, self.table_metiers, p.metier, niveau)
                # B278 (Matteo 13784) : un métier relié à une chaîne du lot L4 la reçoit après ses formations, comme une des
                # voies (jamais la seule) ; un nom qui désigne plusieurs métiers n'en reçoit aucune.
                r = Resultat(texte=texte, valeurs=valeurs, meta=meta)
                if self.l4 and len(meta.get("metiers_ids") or []) == 1:
                    from src.v2 import chaines_l4 as cl
                    for cle in cl.chaines_du_metier(meta["metiers_ids"][0]):
                        t2, m2, v2 = cl.chaine(cle, tete=cl.TETE_METIER.format(titre=cl.TITRES[cle]))
                        r = self._avec_chaine(r, Resultat(texte=t2, valeurs=v2, meta=m2))
                return r
            else:
                site = self._metiers_site(p.id) if p.id else None
                if site is not None:
                    return site
                texte, meta, valeurs = mt.depuis_formation_v06(con, self.par_id, p.id, p.mention, regroupe=self.l4,
                                                               famille=getattr(p, "famille", None))
                # B220 : la chaîne de procédure d'une fiche du lot L4 (pas celle du droit : ses métiers suffisent ici).
                chaine = self._chaine_l4(p.id) if p.id else None
                if chaine is not None and chaine.meta["chaine_l4"] != "droit":
                    return self._avec_chaine(Resultat(texte=texte, valeurs=valeurs, meta=meta), chaine)
            return Resultat(texte=texte, valeurs=valeurs, meta=meta)
        if p.metier:
            niveau = getattr(getattr(etat, "profil", None), "niveau_actuel", None)    # M7 : public de la transition
            texte, meta = mt.vers_parcours(con, self.table_metiers, p.metier, niveau)
        else:
            texte, meta = mt.depuis_formation(con, self.par_id, p.id, p.mention)
        return Resultat(texte=texte, meta=meta)

    def _metiers_site(self, fid: str) -> Resultat | None:
        """Recette v2t, R1 du 30/10 (D-R1-3, Q8) : metiers sur une fiche du site rendait « pas de métiers dans les
        sources » alors que la fiche porte les métiers que la page de la formation cite (conception A : des valeurs,
        jamais des liens relus). Rendus ici, dits cités par l'université, avec leur page. Jamais pour une L1 (K-T1 :
        la L1 n'a pas de métier ; aucune fiche du site n'est une L1 dans la base du gel, mesure du 30/10)."""
        s = self.site.get(fid)
        if s is None or s["annee"] == "L1" or sabotage() == "metiers_site_ignores":
            return None
        from src.collect.graphe_debouches import LICENCES_EXPOSEES
        lignes = self.base.con.execute(
            "SELECT v.champ, v.valeur_texte, s.url, f.intitule, f.etablissement FROM valeur v "
            "JOIN source s ON s.source_id = v.source_id JOIN formation f ON f.id = v.id "
            "WHERE v.id = ? AND v.champ IN ('site_metiers', 'site_metiers_onisep') AND v.statut = 'disponible' "
            f"AND s.licence_statut IN ({', '.join('?' * len(LICENCES_EXPOSEES))}) ORDER BY v.champ",
            (fid, *LICENCES_EXPOSEES)).fetchall()
        par_champ = {champ: (texte, url) for champ, texte, url, _, _ in lignes if texte}
        if "site_metiers" not in par_champ:
            return None
        intitule, etab = lignes[0][3], lignes[0][4]
        texte, url = par_champ["site_metiers"]
        out = [f"[{fid}] {intitule} : métiers que {etab} cite sur la page de la formation (selon l'université, page lue "
               f"le 22/10/2026 : {url}) : {texte}."]
        if "site_metiers_onisep" in par_champ:
            out.append(f"Fiches métier de l'Onisep vers lesquelles cette page renvoie : {par_champ['site_metiers_onisep'][0]}."
                       if sabotage() == "dauphine_r7_avant" else      # R7 (G8 N3) : rapprochées, pas citées
                       f"Fiches métier de l'Onisep rapprochées par relecture de ces métiers (la page ne les cite pas "
                       f"sous ce nom) : {par_champ['site_metiers_onisep'][0]}.")
        out.append("Ce sont les métiers que l'université cite pour cette formation : ni une condition d'accès, ni le "
                   "devenir mesuré des diplômés.")
        return Resultat(texte="\n".join(out), meta={"nb": len(texte.split(" ; ")), "metiers_site": True, "selon": etab})

    def trouver_commune(self, p: TrouverCommune, etat=None) -> Resultat:
        c = bc.trouver_commune(self.base, p.nom, p.departement)
        # B76 : à côté des homonymes exacts, les communes au nom composé qui accueillent des formations, proposées.
        exactes = {x["code_insee"] for x in c}
        composees = [] if sabotage() == "commune_stricte" else [
            x for x in communes_composees(self.base, p.nom, p.departement) if x["code_insee"] not in exactes]
        if not c and not composees:
            return Resultat(texte=f"aucune commune nommée {p.nom!r}", meta={"nb": 0})
        ligne = lambda x: f"- {x['nom']} : code INSEE {x['code_insee']}, département {x['code_departement']}, {x['region']}"  # noqa: E731
        texte = "\n".join(ligne(x) for x in c)
        if composees:
            texte += ("\n" if texte else "") + (f"Communes au nom composé qui commencent par {p.nom!r} et accueillent des "
                                                 "formations :\n" + "\n".join(ligne(x) for x in composees))
        return Resultat(texte=texte, meta={"nb": len(c) + len(composees)})

    def lister_valeurs(self, p: ListerValeurs, etat=None) -> Resultat:
        # M6c : les filières d'un type « cs » comptent aussi les fiches entrées par leur intitulé (CS_PAR_INTITULE), comme
        # la recherche ; sans cela la liste ne nommait que les 28 filières reliées à un diplôme (base de contrôle, 18/11).
        en_plus = _cs_par_intitule() if p.types and "cs" in p.types else None
        v = bc.lister_valeurs(self.base, p.champ, p.types, en_plus)
        if p.champ == "type" and sabotage() != "types_figes":
            # B29 : seulement les valeurs que le filtre `types` de cette version admet (« autre » et « master » étaient
            # annoncés et refusés ; MESURE-b24-b29 du 08/10).
            admis = set(get_args(TypeFormationL4 if self.l4 and self.perimetre is not None and self.metiers_v06 else
                                 TypeFormationEco if self.perimetre is not None and self.metiers_v06 else
                                 TypeFormationCs if self.metiers_v06 else TypeFormation))
            v = [x for x in v if x[0] in admis]
        if p.champ == "type" and self.metiers_v06 and (not p.types or "cs" in p.types):
            # B26 : le type calculé est une valeur admise du filtre ; ses fiches restent comptées aussi dans « autre ».
            n = len(self.cs_filiere)
            v = sorted([*v, ("cs", n)]) if n else v
        if p.champ == "type" and self.perimetre is not None and self.metiers_v06 and (not p.types or "dcg" in p.types) \
                and self.dcg_ids:
            v = sorted([*v, ("dcg", len(self.dcg_ids))])     # lot 1 éco-gestion : comptés aussi dans « autre »
        return Resultat(texte=f"{p.champ} : " + " ; ".join(f"{x} ({n})" for x, n in v), meta={"nb": len(v)})

    def lire_fiche(self, p: LireFiche, etat=None) -> Resultat:
        """Une fiche (`id`) ou plusieurs (`ids`, au plus 5, un seul appel compté : amendement v2, section 3 ; au palier 1,
        8 questions sur 30 ont atteint le plafond de 6 en lisant les fiches une par une, F-R03 en demandait 14)."""
        demandes = ([p.id] if p.id else []) + list(p.ids or [])
        if not demandes:
            raise bc.FiltreInvalide("donner « id » (une fiche) ou « ids » (jusqu'à 5 fiches)")
        if len(demandes) > 5:
            raise bc.FiltreInvalide("au plus 5 fiches par appel")
        definies: set[str] = set()   # T4 : une définition par notion et par appel (CONTRAT-etape4, section 7)
        from src.v2 import ecoles as ec                 # V3b : fiches des concours communs (`concours:<clé>`)
        res = [ec.lire_concours(self, i.strip().strip("[]")) if i.strip().strip("[]").startswith("concours:")
               else self._lire_une(i.strip().strip("[]"), p.detail, definies) for i in dict.fromkeys(demandes)]
        for x in res:
            x.meta.setdefault("valeurs_rendues", 0)
            x.meta.setdefault("valeurs_fiche", 0)
        # B278 (Matteo 13784) : la chaîne d'une fiche du lot L4 lue (pas celle du droit, comme `metiers`), une fois par
        # chaîne et par appel, après les fiches.
        chaines = [] if not self.l4 else [c for c in (self._chaine_l4(i.strip().strip("[]"))
                                                       for i in dict.fromkeys(demandes)) if c is not None]
        vues: set[str] = set()
        chaines = [c for c in chaines if c.meta["chaine_l4"] != "droit"
                   and not (c.meta["chaine_l4"] in vues or vues.add(c.meta["chaine_l4"]))]
        if len(res) == 1:
            r = res[0]
            for c in chaines:
                r = self._avec_chaine(r, c)
            return r
        tete = "Définitions données une fois par notion, avec la première fiche qui la porte."
        bornes = self._bornes_lues([v for r in res for v in r.valeurs], len(res))
        r = Resultat(texte=tete + "\n\n" + "\n\n---\n\n".join(r.texte for r in res) + bornes,
                     valeurs=[v for r in res for v in r.valeurs],
                     ids=[i for r in res for i in r.ids],
                     meta={"detail": p.detail, "fiches": len(res),
                           "valeurs_rendues": sum(r.meta["valeurs_rendues"] for r in res),
                           "valeurs_fiche": sum(r.meta["valeurs_fiche"] for r in res)})
        for c in chaines:
            r = self._avec_chaine(r, c)
        return r

    def _bornes_lues(self, valeurs: list[dict], nb_fiches: int) -> str:
        """B241 : sur les fiches lues dans cet appel, min et max des champs de BORNES_LECTURE portés par au moins deux
        fiches (valeurs de la fiche elle-même, pas d'un prédécesseur), avec la fiche de chaque borne. Rien en v2r."""
        if not self.l4 or sabotage() == "bornes_ignorees":
            return ""
        morceaux = []
        for cle, lib, symbole in BORNES_LECTURE:
            vs = [v for v in valeurs if v.get("cle") == cle and not v.get("portee")]
            if len({v["id"] for v in vs}) < 2:
                continue
            bas, haut = min(vs, key=lambda v: (v["valeur"], v["id"])), max(vs, key=lambda v: (v["valeur"], v["id"]))
            morceaux.append(f"{lib} de {_fr(bas['valeur'])} {symbole} [{bas['id']}]{self._marque_borne(bas['id'])} à "
                            f"{_fr(haut['valeur'])} {symbole} [{haut['id']}]{self._marque_borne(haut['id'])} "
                            f"({len({v['id'] for v in vs})} fiches)")
        if not morceaux:
            return ""
        return (f"\n\nSur les {nb_fiches} fiches lues dans cet appel : " + " ; ".join(morceaux)
                + ". Une fourchette ou un « au mieux » sur ces fiches se lit ici.")

    def _lire_une(self, id_: str, detail_demande: bool, definies: set[str] | None = None) -> Resultat:
        f = self.formats
        fiche = sans_cout_voisin(bc.lire_fiche(self.base, id_), self._indiscernables())   # R3, B699 (24/11)
        tout = fiche["valeurs"]
        detail = detail_demande or sabotage() == "essentiel_tout"
        # V3b couche 1, C3 : les champs `ecole_*` se rendent par la fiche type (src/v2/ecoles.py), jamais par le rendu
        # générique (leur valeur est une phrase ou un JSON) ; ils ne comptent pas dans les « autres chiffres ».
        from src.v2 import ecoles as ec
        tout = {k: v for k, v in tout.items() if not ec.est_champ_ecole(k)}
        if ec.prix_ecole(self, fiche["formation"]["id"]):
            # R1 (Jarvis, 18/11) : une fiche d'école n'affiche qu'un prix, celui de sa fiche type ; le coût Onisep de la
            # base (`cout.*`, 52 fiches, mesure du 18/11) sort du rendu et du compte des autres chiffres.
            tout = {k: v for k, v in tout.items() if not notion(k).startswith("cout")}
        if ec.devenir_ecole(self, fiche["formation"]["id"]):
            # S-12 (relecture d'affichage du 18/11) : l'absence générique d'insertion ne sort pas à côté du devenir des
            # diplômés de l'école ; un chiffre d'insertion disponible, lui, reste.
            tout = {k: v for k, v in tout.items() if not (notion(k) == "insertion" and v["statut"] != "disponible")}
        prix_court = set() if detail else prix_prive_court(fiche["formation"], tout, self._indiscernables())
        gardees = tout if detail else {k: v for k, v in tout.items() if notion(k) in _essentiel() | prix_court}
        sources: list[str] = []
        l_ecole, v_ecole = ec.lignes_ecole(self, fiche)
        # B571 : dans lire_fiche, la délivrance est dite par la ligne « Diplôme délivré par X » (lignes_ecole) ; l'en-tête ne
        # la répète pas (contre-relecture R2 du 24/11). Les listes, sans cette ligne, gardent la marque (_designation).
        entete = f._entete({**fiche, "formation": {**fiche["formation"], "intitule": intitule_lisible(fiche["formation"]),
                                                   "statut": ec.statut_entete(self, fiche["formation"]["id"],
                                                                              fiche["formation"].get("statut"))}})
        lignes = ([entete] + ligne_nom_parcoursup(fiche["formation"]) + l_ecole + self._nature_diplome(fiche["formation"]["id"])
                  + self._ligne_prepa(fiche["formation"]["id"]) + self._ligne_sante(fiche["formation"]["id"]))
        definies = set() if definies is None else definies
        if ("non_selective" not in definies and sabotage() != "non_selective_sans_definition"
                and _non_selective_sous_100(fiche)):
            # F-HSAN-02 (rebanc PASS/LAS du 12/10) : une fois par appel, comme les autres définitions (T4).
            from src.v2 import sante as st
            lignes.append(st.definition_non_selective())
            definies.add("non_selective")
        if "selective" not in definies and sabotage() != "selective_sans_definition" and _selective_avec_taux(fiche):
            lignes.append(definition_selective())      # B780 : une fois par appel, comme la non sélective
            definies.add("selective")
        nationales = None if sabotage() == "national_taux_seul" else parts_nationales(gardees)
        # M1, bloc national (Jarvis 03/12, « partout » de Matteo 16456) : la même fabrique que la ligne d'établissement,
        # périmètre « France entière ». Levier `national_m1_avant` : les trois parts d'avant reviennent.
        nat_m1 = None
        if nationales is not None and nationales["parts"] and sabotage() != "national_m1_avant":
            nat_m1 = m1.national(self.base.con, fiche["formation"]["id"],
                                 {notion(k): (v.get("valeur"), v.get("millesime")) for k, v in gardees.items()
                                  if notion(k) in NATIONAUX and v.get("statut") == "disponible"})
        petit, parts_dites = ligne_petit_effectif(self.base.con, fiche["formation"]["id"]), False
        for champ, entrees in f._par_champ(gardees).items():
            if nationales is not None and champ in NATIONAUX:
                if champ == NATIONAUX[0] or NATIONAUX[0] not in gardees:
                    lignes.append(_ligne_nationale(nationales, f._renvoi(sources, nationales["source_id"]), nat_m1))
                continue
            if champ in PARTS_ADMIS and not parts_dites:
                parts_dites = True
                if petit is not None:
                    lignes.append(petit)
            definir = champ not in definies and sabotage() != "definitions_supprimees"
            alt = self._ligne_alternance(fiche, entrees, sources, definir) if champ == "alternance" else None
            if champ == "taux_acces" and sabotage() != "taux_acces_definition_avant":
                cle_def = f"taux_acces@{fiche['formation']['espace']}"     # une définition par espace (Parcoursup, master)
                definir = cle_def not in definies and sabotage() != "definitions_supprimees"
                alt = ligne_taux_acces(f, entrees, sources, definir, fiche["formation"]["espace"])
                if definir:
                    definies.add(cle_def)
            ligne_ch = reserve_absence(champ, entrees, alt or f._ligne_champ(champ, entrees, sources,
                                                                             avec_definition=definir))
            if champ == "voeux_recherche_contrat" and sabotage() != "apprentissage_m1_absent":
                # M1, C1 (ordre 2026-12-03-1124) : la définition circulaire de la base (« Candidats en recherche de
                # contrat ») cède la place à la phrase et à la note validées, les mêmes que sur le site.
                ap = m1.apprentissage_de(self.base.con, fiche["formation"]["id"])
                if ap:
                    ligne_ch = re.sub(r"\. Définition : .*$", ".", ligne_ch) + " " + " ".join(
                        x for x in (ap["phrase"], ap["note"]) if x)
            lignes.append(ligne_ch)
            lignes += self._textes_site(fiche["formation"]["id"], champ, entrees)
            definies.add(champ)
        valeurs = _valeurs_structurees(fiche["formation"]["id"],
                                       {k: v for k, v in gardees.items() if nationales is None or notion(k) not in NATIONAUX},
                                       self.libelles)
        if nat_m1 is not None:
            valeurs += valeurs_national_m1(nat_m1, fiche["formation"]["id"], nationales)
        elif nationales is not None and nationales["parts"]:
            cles_parts = tuple(f"insertion_nationale.part_{k}" for k, _ in PARTS_NATIONALES)
            valeurs += [{"valeur": float(x), "unite": "pct", "id": fiche["formation"]["id"], "cle": c,
                         "source_id": nationales["source_id"], "portee": "nationale",
                         "libelle": f"Diplômés de la mention en France, 12 mois après, {lib} (chiffre national)"}
                        for c, (_, lib), x in zip(cles_parts, PARTS_NATIONALES, nationales["parts"])]
            valeurs.append({"valeur": float(nationales["suivis"]), "unite": "effectif", "id": fiche["formation"]["id"],
                            "cle": "insertion_nationale.suivis", "source_id": nationales["source_id"],
                            "portee": "nationale", "libelle": "Diplômés de la mention suivis en France (chiffre national)"})
        valeurs += v_ecole
        if detail or "insertion" in gardees:
            rendues: list[tuple[int, dict]] = []          # B496 : (index de la ligne rendue, ligne d'insertion)
            # Lot 3 M1 (ordre 2026-12-10-1750) : les lignes InserJeunes rendues sont celles du site (B859), de l'option de
            # la fiche (B858), chacune par ses phrases ; levier `insertion_m1_avant` : toutes les lignes, comme avant.
            avant_m1 = sabotage() == "insertion_m1_avant"
            bts_liste = [] if avant_m1 else m1.phrases_bts(fiche["formation"].get("intitule"), fiche["insertion"])
            bts = {id(lg): ph for lg, ph in bts_liste}
            # B860 (ordre 2026-12-10-2040) : les lignes InserJeunes retenues dans l'ordre de `phrases_bts` (nouveau
            # programme, BTS en deux ans, d'abord), l'ordre du site, à leurs places dans la liste de la fiche.
            suite = iter([lg for lg, _ in bts_liste])
            for lg in [next(suite) if id(x) in bts else x for x in fiche["insertion"]]:
                if lg.get("dispositif") == "InserJeunes" and not avant_m1 and id(lg) not in bts:
                    continue
                master_du_fil = self.fil and fiche["formation"]["espace"] == "mm"
                # M1 (ordre 2026-12-03-1124) : une ligne InserSup s'écrit par les phrases validées (src/v2/insertion_m1.py),
                # les mêmes que celles du site ; les autres lignes (salaire seul) comme avant.
                ph = None if avant_m1 else bts.get(id(lg)) or m1.pour_ligne(
                    self.base.con, lg, fiche["formation"].get("type"))
                corps = corps_insertion_m1(ph, lg, detail) if ph else None
                chiffres = [] if ph else _chiffres_insertion(lg, dire_sans_taux=not master_du_fil, detail=detail)
                if corps or chiffres:
                    ligne = (f"- Insertion ({lg['dispositif']}, promotion {lg['promotion']}, {lg['diplome']}, "
                             f"{lg['etablissement']}, {f._renvoi(sources, lg['source_id'])}) : "
                             + (corps or " ; ".join(chiffres)))
                    if not ph and self.fil and fiche["formation"]["espace"] == "mm":
                        ligne += _portee_insertion_master(lg)
                    lignes.append(ligne)
                    if ph is None:                        # M1 : le périmètre d'une série numérotée le dit déjà
                        rendues.append((len(lignes) - 1, lg))
                # Libellé lisible (lot C, palier 0 : la réponse de secours affichait « insertion.taux_emploi_... »).
                # Aucun ne dit « du cycle », « par an » ni « annuel » : le vérificateur de libellé n'en est pas changé.
                # B17 : un taux du BTS SN, prédécesseur d'un CIEL, porte sa portée (le vérificateur exige que la
                # phrase nomme le SN, comme il exige « national » pour un chiffre national).
                relation = json.loads(lg.get("perimetre_json") or "{}").get("predecesseur")
                pred = "predecesseur" if relation else None
                # Lot insertion : le nom de l'ancien BTS quand ce n'est pas le SN (message de réécriture juste).
                ancien = _ancien_bts(relation, lg.get("diplome"))
                # On ne déclare que ce qui est écrit. M1 : les phrases déclarent elles-mêmes leurs nombres
                # (`valeurs_insertion_m1`) ; restent le salaire, et les taux à 6 et 18 mois en vue détaillée. Avant M1
                # (point 2, option A, repli et levier `insertion_m1_avant`) : trois parts, sortis en vue détaillée.
                ecrites = None if (ph is None and parts_insersup(lg) is None) else (
                    {"salaire_median_net_12m_eur"}
                    | ({"taux_emploi_salarie_fr_6m", "taux_emploi_salarie_fr_18m", "taux_emploi_6m"} if detail else set())
                    | ({"effectif_sortants"} if detail and ph is None else set()))
                valeurs += [{"valeur": float(lg[col]), "unite": INSERTION_UNITE[u], "portee": pred,
                             **({"predecesseur_nom": ancien} if ancien else {}),
                             "id": fiche["formation"]["id"], "cle": f"insertion.{col}", "source_id": lg["source_id"],
                             "libelle": "" if sabotage() == "libelles_absents" else
                             f"Insertion, {lib} ({lg['dispositif']}, promotion {lg['promotion']}, {lg['diplome']})"}
                            for col, lib, u in INSERTION_RENDUE if lg.get(col) is not None and u in INSERTION_UNITE
                            and (ecrites is None or col in ecrites)]
                # M1 : les nombres que les phrases écrivent (écart 10 arbitré par Jarvis le 03/12 : la valeur écrite, « 7 sur
                # 10 » déclaré 70 %, et les effectifs écrits) ; la ligne entière part avec, pour le secours (B415).
                if ph is not None:
                    valeurs += valeurs_insertion_m1(ph, lg, fiche["formation"]["id"], pred, corps)
                else:
                    # Point 2, grain de l'établissement (avant M1, levier `insertion_m1_avant`) : les trois parts.
                    valeurs += valeurs_parts_insersup(lg, fiche["formation"]["id"], pred)
            for i in sorted((i for i, _ in deux_lignes_insertion(rendues, fiche["formation"]["type"])), reverse=True):
                lignes.insert(i + 1, PHRASE_DEUX_LIGNES.format(regime=next(
                    lg["regime"] for j, lg in rendues if j == i)))
        if detail:
            marquer = sabotage() != "alternance_critere_tu"
            for al in fiche["alternance_liens"]:
                cap = (f", {_fr(al['capacite'])} {fd.accorder(al['capacite'], 'places')}"
                       if al.get("capacite") is not None else "")
                # M3 (= B467) : chaque lien dit s'il vient du même établissement ou de la seule commune.
                marque = ("" if not marquer else " (même établissement)" if al.get("rattachee_par") == "uai"
                          else " (autre établissement de la commune)" if al.get("rattachee_par") == "commune" else "")
                lignes.append(f"- Existe en apprentissage{marque} : {al['etablissement']}, {al['commune']}{cap} "
                              f"({al['id_apprentissage']})")
                if al.get("capacite") is not None:
                    valeurs.append({"valeur": float(al["capacite"]), "unite": "places", "id": al["id_apprentissage"],
                                    "cle": "alternance_lien.capacite", "source_id": None,
                                    "libelle": "" if sabotage() == "libelles_absents" else
                                    f"Places en apprentissage, {al['etablissement']}, {al['commune']}"})
        else:
            # M19 (relecture de la prod) : la ligne « Coût : non disponible » de la vue détaillée n'était ni comptée ni
            # nommée (11 554 fiches au coût non disponible, mesure du 17/11) ; un coût disponible n'a pas de ligne à lui
            # (ses détails sont comptés à part). Levier `jargon_moteur_avant` : le compte d'avant.
            cout = tout.get("cout")
            sans = {"cout"} if (sabotage() == "jargon_moteur_avant" or cout is None
                                or cout["statut"] == "disponible") else set()
            autres = sorted({notion(k) for k in tout} - _essentiel() - sans - prix_court)
            if autres:
                noms = [self.libelles.get(n) or n for n in autres]
                reste = f", et {len(noms) - AUTRES_MAX} autres" if len(noms) > AUTRES_MAX else ""
                lignes.append(f"- {len(noms)} {'autre chiffre' if len(noms) == 1 else 'autres chiffres'} sur cette fiche (lire_fiche avec detail=true), dont : "
                              + ", ".join(noms[:AUTRES_MAX]) + reste)
        # Vague 2 (GO de Jarvis du 16/11) : poursuites d'études citées par l'Onisep pour le diplôme de la fiche ; un compte
        # en mode essentiel, la liste en détail (src/v2/poursuites.py). Rien sans lien `poursuite_onisep` en base.
        from src.collect.graphe_debouches import LICENCES_EXPOSEES, STATUTS_EXPOSES
        from src.v2 import poursuites as po
        ps = po.lire(self.base.con, fiche["formation"]["id"], STATUTS_EXPOSES, LICENCES_EXPOSEES)
        if ps:
            lignes += po.rendre(ps, detail, f._renvoi(sources, po.SOURCE))
        if sources:     # mineur de la revue du 17/11 : plus de « Sources : » vide quand aucun chiffre n'est rendu
            lignes.append(f._legende(sources))
        return Resultat(texte="\n".join(lignes), valeurs=valeurs, ids=[fiche["formation"]["id"]],
                        meta={"detail": detail, "valeurs_rendues": len(gardees), "valeurs_fiche": len(tout)})

    def _ligne_alternance(self, fiche: dict, entrees: list, sources: list[str], definir: bool) -> str | None:
        """M1 et M3 (relecture de la prod) : la ligne « Existe en alternance » dit le critère au lieu d'un « oui » ou d'un
        « non » nus. Le contrat de la donnée l'exige (results/donnee_etape_b/CONTRACT.md, 4 b, périmètre confirmé par
        Matteo 10584 : « avec rattachement qui dit le critère employé ») ; le rendu le perdait. Mesure du 17/11 sur la
        base servie (relecture-prod/M1.md, M3.md) : 17 357 « non » nus, dont 572 masters à jumelle en alternance ; 292
        « oui » tenus de la seule commune (B467). None hors de ces cas (valeur absente, non disponible, plusieurs
        sessions) : la ligne générique. Levier : `alternance_critere_tu`."""
        if sabotage() == "alternance_critere_tu" or len(entrees) != 1:
            return None
        v = entrees[0][1]
        espace, fid = fiche["formation"]["espace"], fiche["formation"]["id"]
        avant = sabotage() == "alternance_phrase_pr_a"
        if espace == "psup" and v["statut"] != "disponible" and not avant:
            # R2 : une seule définition de l'alternance, quel que soit l'état de la valeur (G5 N7, G6 N3, G7 N4 :
            # l'ancienne, « la même formation existe aussi en apprentissage (liste dans le détail) », restait servie
            # quand la valeur est non disponible).
            ligne = self.formats._ligne_champ("alternance", entrees, sources, avec_definition=False)
            return ligne + (f". Définition : {DEFINITION_ALTERNANCE_PSUP}" if definir else "")
        if v["statut"] != "disponible" or v.get("valeur") not in (0, 1):
            return None
        renvoi = f"{v.get('millesime') or ''}, {self.formats._renvoi(sources, v.get('source_id'))}".strip(", ")
        if espace == "mm":
            if v["valeur"]:
                texte = "oui, MonMaster marque cette entrée en alternance"
            else:
                texte = "cette entrée MonMaster n'est pas marquée en alternance"
                jumelles = [j for j in self._masters_en_alternance().get(
                    (fiche["formation"]["intitule"], fiche["formation"]["etablissement"]), []) if j != fid]
                if jumelles:
                    texte += (" ; le même master existe en alternance dans cet établissement : "
                              + ", ".join(f"[{j}]" for j in jumelles))
            definition = "Pour un master : MonMaster marque chaque entrée en alternance ou non"
        elif espace == "psup" and avant:
            # Levier `alternance_phrase_pr_a` (R2) : les phrases de la PR A, mot pour mot.
            liens = fiche["alternance_liens"]
            uai = [al for al in liens if al.get("rattachee_par") == "uai"]
            if v["valeur"] and uai:
                texte = "oui, le même diplôme existe en apprentissage dans cet établissement"
                if len(uai) < len(liens):
                    texte += ", et dans d'autres établissements de la commune"
                texte += " (liste dans le détail)"
            elif v["valeur"] and liens:
                texte = ("pas dans cet établissement ; le même diplôme existe en apprentissage dans la commune, dans "
                         "d'autres établissements (liste dans le détail)")
            elif v["valeur"]:
                return None
            else:
                texte = ("aucune entrée en apprentissage en 1re année pour ce diplôme dans les données Parcoursup, ni dans "
                         "cet établissement ni dans sa commune ; une alternance plus tard dans le cursus n'est pas couverte")
            definition = ("Pour une formation Parcoursup : le même diplôme proposé en apprentissage, en 1re année, dans le "
                          "même établissement ou la même commune (données Parcoursup de l'apprentissage)")
        elif espace == "psup":
            # R2 (contre-relecture de la PR A, 18/11) : la phrase ne dit que ce que la donnée tient. Mesure du 18/11 sur
            # la base servie 0cf2d76283bc : 811 fiches à alternance = 0 ont une fiche d'apprentissage de même type,
            # filière et spécialité dans leur commune (psup:10032, Poissy ; G6 N2 en comptait 810). Cause, dans la
            # donnée : le jeu de l'apprentissage écrit le département sur trois chiffres (« 078 ») et
            # `ReferentielCommunes.resoudre("Poissy", "078")` ne trouve pas la commune, donc le rattachement par
            # commune de `src/collect/alternance.py` échoue (correction de la base dans la PR B). D'ici là, « ni dans sa
            # commune » est faux, et « pas dans cet établissement » redit une absence comme un non (G1 N-2, psup:9555).
            # « Ce diplôme » ne va pas aux CPGE ni aux FCIL (G1 N-3, G7-03) : « cette formation ». La liste suit la
            # ligne dans la vue détaillée, la seule qui la rend (G6 N4) : « plus bas ».
            liens = fiche["alternance_liens"]
            uai = [al for al in liens if al.get("rattachee_par") == "uai"]
            if v["valeur"] and uai:
                texte = "oui, le même diplôme existe en apprentissage dans cet établissement"
                if len(uai) < len(liens):
                    texte += ", et dans d'autres établissements de la commune"
                texte += " (liste plus bas)"
            elif v["valeur"] and liens:
                texte = ("le même diplôme existe en apprentissage dans d'autres établissements de la commune (liste plus "
                         "bas) ; aucune entrée n'est rattachée à cet établissement lui-même dans ces données, ce qui ne "
                         "prouve pas qu'il n'en propose pas")
            elif v["valeur"]:
                return None
            else:
                texte = ("aucune entrée en apprentissage n'est rattachée à cette formation dans les données Parcoursup de "
                         "l'apprentissage ; ce n'est pas la preuve qu'elle n'existe pas en alternance, y compris dans sa "
                         "commune")
            definition = DEFINITION_ALTERNANCE_PSUP
        else:
            return None
        libelle = (self.formats.champs.get("alternance") or {}).get("libelle") or "Existe en alternance"
        ligne = f"- {libelle} : {texte} ({renvoi})"
        if definir:
            nd = ((self.formats.champs.get("alternance") or {}).get("ne_dit_pas") or "").strip()
            ligne += f". Définition : {definition}" + (f". Ne dit pas : {nd.rstrip('.')}" if nd else "")
        return ligne

    SITE_INTITULES = ("site_programme_ue", "site_metiers", "site_metiers_onisep")

    def _textes_site(self, fid: str, champ: str, entrees: list) -> list[str]:
        """M18b, M18c (relecture de la prod) : une valeur du site d'une université qui porte un nombre ET des intitulés
        (unités d'enseignement, métiers) ne rendait que le nombre, alors que sa définition promet « nombre et
        intitulés » (148 fiches pour le programme, 34 pour les métiers, mesure du 17/11) ; les dates de candidature sont
        citées sans année par la page (101 fiches sur 101), ce qui est dit. Levier `dauphine_avant`."""
        if sabotage() == "dauphine_avant" or not champ.startswith("site_"):
            return []
        v = entrees[0][1] if len(entrees) == 1 else None
        if v is None or v["statut"] != "disponible":
            return []
        if champ == "site_candidature" and "dates citées" in str(v.get("valeur")) \
                and not re.search(r"\b20\d\d\b", str(v.get("valeur"))):
            return ["  Ces dates sont citées sans année par la page de l'université : à revérifier sur son site avant "
                    "de candidater."]
        if champ in self.SITE_INTITULES:
            r = self.base.con.execute("SELECT valeur_texte FROM valeur WHERE id = ? AND champ = ? AND valeur_texte IS NOT "
                                      "NULL", (fid, champ)).fetchone()
            if r and r[0]:
                if sabotage() == "dauphine_r7_avant":
                    return [f"  Intitulés, tels que la page les cite : {r[0]}"]
                # R7 (contre-relecture de la PR A, 18/11) : les fiches métier de l'Onisep sont rapprochées par
                # relecture, la page ne les cite pas sous ce nom (G8 N3 : « contrôleur/euse de gestion » pour « Contrôle
                # de gestion ») ; une page à deux parcours cite des unités deux fois, la liste les dit une fois (G8 N4 :
                # « 36 UE », moitié en double, univ:d2c04e5dd45). Levier `dauphine_r7_avant`.
                if champ == "site_metiers_onisep":
                    return [f"  Fiches métier de l'Onisep rapprochées par relecture (la page ne les cite pas sous ce "
                            f"nom) : {r[0]}"]
                items = [x.strip() for x in r[0].split(" ; ") if x.strip()]
                uniques = list(dict.fromkeys(items))
                if len(uniques) < len(items):
                    return [f"  Intitulés, tels que la page les cite ({len(uniques)} distincts : la page en cite "
                            f"plusieurs dans plus d'un parcours) : {' ; '.join(uniques)}"]
                return [f"  Intitulés, tels que la page les cite : {r[0]}"]
        return []

    def _masters_en_alternance(self) -> dict[tuple, list[str]]:
        """M1 : masters marqués en alternance par (intitulé, établissement), lus une fois."""
        if getattr(self, "_mm_alternance", None) is None:
            self._mm_alternance: dict[tuple, list[str]] = {}
            for fid, intitule, etab in self.base.con.execute(
                    "SELECT f.id, f.intitule, f.etablissement FROM formation f JOIN valeur v ON v.id = f.id "
                    "AND v.champ = 'alternance' AND v.valeur_num = 1 AND v.statut = 'disponible' "
                    "WHERE f.espace = 'mm' ORDER BY f.id"):
                self._mm_alternance.setdefault((intitule, etab), []).append(fid)
        return self._mm_alternance

    def _nature_diplome(self, fid: str) -> list[str]:
        """B30, M1 (go de Matteo 11929) : le diplôme auquel la fiche est reliée, avec sa nature, son niveau et sa durée
        quand son noeud les porte (Idéo-Actions), même donnée et même rendu que metiers. Mesure du 08/10
        (mesures/tours_cs.txt) : à « ça dure combien ? », le modèle lit la fiche (4 tours sur 6), jamais metiers, et la
        fiche ne disait pas la durée. Seuls les deux noeuds dn:cs: portent ces attributs (82 fiches) ; rien hors v2i."""
        from src.v2 import metiers as mt
        if not self.metiers_v06 or sabotage() == "fiche_sans_nature":
            return []
        con = self.base.con
        lignes = []
        for (noeud,) in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = 'releve_de' "
                                    "AND type_vers = 'diplome_national' ORDER BY vers", (fid,)):
            nature = mt._ce_qu_est(con, noeud)
            if nature:
                lib = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (noeud,)).fetchone()[0]
                lignes.append(f"- Diplôme : {lib}{nature}")
                acces = mt._acces_cs(noeud)      # B36 (lot prépas) : la condition d'accès de l'arrêté de création
                if acces:
                    lignes.append(f"- {acces}")
        return lignes

    def _ligne_prepa(self, fid: str) -> list[str]:
        """Lot prépas : une fiche de prépa dit qu'elle ne mène directement à aucun métier, ses 2e années dans le lycée
        (MESR 2025-2026) et où lire sa suite. Mesure du 09/10 (test d'accès, acces_prepas_b967.json) : lire_fiche sur
        une MPSI ne disait rien de la 2e année."""
        from src.v2 import prepas as pp
        f = self.par_id.get(fid)
        if not self.metiers_v06 or not pp.est_prepa(f):
            return []
        if f["type"] == "cpge":
            ligne = ("- Classe préparatoire : elle ne délivre pas de diplôme et ne mène directement à aucun métier ; sa "
                     "suite (2e année, concours, écoles qui y recrutent) : suites avec l'identifiant de cette fiche.")
        else:
            # Éclaireur du 09/10 (P6) : la phrase des CPGE, servie ici à une CUPGE, a été reprise telle quelle ; elle
            # n'est pas établie pour un parcours d'université (PHRASE_CUPGE).
            ligne = f"- {pp.PHRASE_CUPGE} Ce que l'établissement déclare préparer : suites avec l'identifiant de cette fiche."
        ly = pp.CHAINE["lycees"]["fiches"].get(fid)
        if ly and ly["sur_place"]:
            ligne += (f" 2e années présentes dans ce lycée en 2025-2026 (MESR-SIES, effectifs CPGE) : "
                      f"{', '.join(ly['sur_place'])}.")
        return [ligne]

    def _ligne_sante(self, fid: str) -> list[str]:
        """Lot PASS/LAS : une fiche PASS ou LAS dit pour qui vaut ce système, où elle permet de candidater et où lire sa
        chaîne. Mesure du 10/10 (test d'accès) : lire_fiche servait les taux nationaux et la réforme, rien sur la suite."""
        from src.v2 import sante as st
        f = self.par_id.get(fid)
        if not self.metiers_v06 or not st.est_pass_las(f):
            return []
        return st.ligne_fiche(self.base.con, fid, f)

    def trouver_formation(self, p: TrouverFormation, etat=None) -> Resultat:
        sante = None if p.types else self._texte_sante(p.texte)
        if sante:
            # Lot PASS/LAS (A5) : la voie santé devient un filtre de type, le reste du texte est cherché.
            p = p.model_copy(update={"types": sante[0], "texte": sante[1] or p.texte})
            ts = termes(sante[1]) if sante[1] else []
        else:
            # N1 de la contre-relecture du 17/11 : « licence pro Lyon », « LP Lyon » ne rendaient aucune licence pro
            # (« LP » trouvait des masters « en LP », lycée professionnel). Comme la voie santé, « licence pro » et « LP »
            # deviennent le type « licence_pro », le reste du texte est cherché. Levier `lp_texte_non_lu`.
            reste = None
            if not p.types and getattr(self, "licence_pro", False) and sabotage() != "lp_texte_non_lu":
                reste = texte_licence_pro(p.texte)
            if reste is not None:
                p = p.model_copy(update={"types": ["licence_pro"]})
                ts = termes(reste) if reste.strip() else []
            else:
                ts = termes(p.texte)
                if not ts:
                    raise bc.FiltreInvalide("texte sans mot utile : donner l'intitulé, l'établissement ou la ville")
        codes, centres = None, []
        if p.commune:
            cands = bc.trouver_commune(self.base, p.commune)
            if not cands and not re.fullmatch(r"\d[\dAB]\d{3}", p.commune.strip()):
                cands = [{"code_insee": self._commune(p.commune)}]  # B76 : complément de lieu, ou l'erreur et ses proches
            codes = {c["code_insee"] for c in cands} or {p.commune.strip()}
            for c in codes:
                try:
                    centres.append(bc._centre(self.base, c)[:2])
                except bc.FiltreInvalide:
                    pass
        types = set(bc._deplier_types(self.base, p.types)) if p.types else None
        grade = frozenset().union(*(self.grade.get(t, ()) for t in types)) if types else frozenset()     # D-R1-2
        cs_nomme = self._cs_trouve(p.texte)

        def distance(f) -> float | None:
            """0 dans la commune, la distance à moins de RAYON_COMMUNE_KM, None au-delà."""
            if codes is None or f["codes_insee"] & codes:
                return 0.0
            d = [bc.haversine_km(la, lo, c[0], c[1]) for la, lo in f["coords"] for c in centres]
            return min(d) if d and min(d) <= RAYON_COMMUNE_KM else None

        cands, par_enrichi, hors = [], set(), []
        enrichir = sabotage() != "enrichissement_ignore"
        # B2 de la revue d'affichage du 17/11 : « licence informatique Lyon » rendait 4 licences pro au score plein. Un
        # texte qui dit « licence » sans « pro », « professionnelle » ni « LP » ne rend jamais une licence pro (décision de
        # Jarvis du 17/11) ; le type « licence_pro » les rend. Levier `lp_trouvees_par_licence`.
        lp_actif = getattr(self, "licence_pro", False)
        demande_lp = bool(types and "licence_pro" in types)
        mots_texte = set(normaliser(p.texte).split())
        exclure_lp = (lp_actif and not demande_lp and bool(mots_texte & {"licence", "licences"})
                      and not mots_texte & {"pro", "professionnelle", "professionnelles", "lp"}
                      and sabotage() != "lp_trouvees_par_licence")
        for f in self.index:
            if exclure_lp and f["id"] in self.lp_ids:
                continue
            mots = f["mots_trouver"] if enrichir else f["mots"]     # sans nom de recherche : les mêmes mots
            if types and f["type"] not in types and not ("cs" in types and f["id"] in self.cs_filiere) \
                    and not ("cupge" in types and self._cupge_par_intitule(f)) \
                    and not ("dcg" in types and f["id"] in self.dcg_ids) and f["id"] not in grade \
                    and not (demande_lp and f["id"] in self.lp_ids):
                continue
            if cs_nomme is not None and f["id"] not in cs_nomme:
                continue
            dist = distance(f)
            if dist is None:
                if ts and f["id"] in self.etranger_paysage:     # B240 : campus à l'étranger, jugé après la sélection
                    trouves = [t for t in ts if any(all(m in mots for m in lec) for lec in t)]
                    if trouves:
                        hors.append((len(trouves) / len(ts), f))
                continue
            if not ts:                     # lot PASS/LAS : rien d'autre que la voie, toutes les fiches du type
                cands.append((1.0, f, [], dist))
                continue
            trouves = [t for t in ts if any(all(m in mots for m in lec) for lec in t)]
            if trouves:
                cands.append((len(trouves) / len(ts), f, trouves, dist))
                if mots is not f["mots"] and len(trouves) > sum(
                        1 for t in ts if any(all(m in f["mots"] for m in lec) for lec in t)):
                    par_enrichi.add(f["id"])
        # B72 : à score égal, une correspondance littérale passe avant une correspondance par un mot de discipline.
        apres = sabotage() != "litteral_apres"
        # M6h (relecture de la prod) : à score égal, une fiche dont l'intitulé n'a aucun mot hors du texte demandé passe
        # devant une voisine qui contient tous ses mots et d'autres (« Educateur Spécialisé » derrière « Educateur
        # Technique Spécialisé », départagés par id). Mesure du 17/11 (relecture-prod/M6.md) : 1 000 fiches pas en tête
        # d'une recherche par leur intitulé exact et leur commune ; 11 sur 1 500 tirées absentes des fiches montrées, le
        # groupe d'égalité étant coupé par id. Levier `intitule_exact_apres`.
        exact = sabotage() != "intitule_exact_apres"
        mots_demandes = set(normaliser(p.texte).split())
        # R5 (contre-relecture de la PR A, 18/11 ; ancien, présent avant la PR A) : « PASS à Paris » sans paramètre de
        # commune trouvait « paris » dans le nom d'établissement d'Orsay (Paris-Saclay) et de Bobigny (Sorbonne Paris
        # Nord) ; les 29 ex aequo étaient départagés par id, Orsay en tête (G3 N1). À score égal, une fiche dont la
        # commune est nommée par le texte passe devant. Levier `commune_du_texte_ignoree`.
        par_commune = sabotage() != "commune_du_texte_ignoree"

        def hors_commune(f: dict) -> bool:
            c = normaliser(f.get("commune") or "").split()
            return not (c and set(c) <= mots_demandes)
        # Contrôle ciblé du 18/11 (effet de bord de R5) : « Master INFORMATION, COMMUNICATION à Dijon » rendait, à score
        # égal, une licence et un BUT de Dijon avant les masters des autres villes. Un type nommé par le texte (« master »,
        # « bts ») départage avant la commune. Levier `type_du_texte_apres_commune`.
        if not hasattr(self, "_types_index"):
            self._types_index = {f["type"] for f in self.index if f.get("type")}
        nommes = [m for m in mots_demandes if m in self._types_index]
        types_du_texte = (set(bc._deplier_types(self.base, nommes))
                          if nommes and sabotage() != "type_du_texte_apres_commune" else set())
        # Relecture d'affichage V3b du 18/11 (S-37, décision de Jarvis) : « Institut Supérieur de Gestion » rendait 10 BTS
        # et un master au score 1,0, aucune fiche de l'ISG ; les siennes, trouvées par leur nom de recherche (enrichi),
        # passaient derrière les correspondances littérales (B72) et le groupe était coupé par id. À score égal, une fiche
        # où l'expression demandée ENTIÈRE (au moins deux mots) se lit telle quelle dans le nom de l'établissement (le sien,
        # ou un nom d'établissement de la couche 1, `alias_nom_ecole`) passe devant ; jamais par un métier ou un domaine lié
        # (EDHEC devant « Génie mécanique », mesure du 18/11). Levier `egalite_phrase_ignoree`.
        phrase = normaliser(p.texte)
        par_phrase = sabotage() != "egalite_phrase_ignoree" and len(phrase.split()) >= 2

        def sans_phrase(f: dict) -> bool:
            return not any(f" {phrase} " in f" {n} " for n in [f["etab_norm"], *f.get("alias_norms", [])])
        cands.sort(key=lambda x: (-x[0], par_phrase and sans_phrase(x[1]), apres and x[1]["id"] in par_enrichi,
                                  exact and not set(x[1]["intitule_norm"].split()) <= mots_demandes,
                                  bool(types_du_texte) and x[1]["type"] not in types_du_texte,
                                  par_commune and hors_commune(x[1]), x[3], x[1]["id"]))
        groupe = sum(1 for c in cands if cands and c[0] == cands[0][0])
        n = groupe if CANDIDATS < groupe <= GROUPE_MAX and sabotage() != "ex_aequo_coupes" else CANDIDATS
        garde = cands[:n]
        out = [{"id": f["id"], "intitule": f["intitule"], "etablissement": f["etablissement"], "commune": f["commune"],
                "type": f["type"], "score": round(s, 2), "distance_km": round(d, 1) if d else None,
                "termes_trouves": [" / ".join(" ".join(lec) for lec in t) for t in tr]} for s, f, tr, d in garde]
        meta = {"requete_normalisee": normaliser(p.texte), "nb_candidats": len(cands), "tronque": len(cands) > n,
                "montres": len(out), "groupe_meilleur_score": groupe}
        voisins = (lambda fil: sum(1 for f in self.index if self.cs_filiere.get(f["id"]) == fil
                                   and distance(f) is not None))
        if not out:
            etabs = sorted({f["etablissement"] for f in self.index})
            proches = difflib.get_close_matches(p.texte, etabs, n=5, cutoff=0.3)
            return self._avec_cs_voisins(
                Resultat(texte=(sante[2] + "\n" if sante else "") + self._las_sur_place(sante, distance,
                                                                                    lieu=codes is not None)
                         + f"aucune formation ne correspond à {p.texte!r} ; établissements proches : {proches}. "
                         + self.perimetre_vide, meta=meta), p.types, None, p.texte, voisins)
        # B23, correctif 1 (go de Matteo 11860) : une recherche tronquée ne dit plus son nombre de candidats. Il compte
        # aussi les correspondances partielles, et il était lu comme un compte de formations (« ma base recense 985 BTS
        # SIO » pour 416 au meilleur score ; docs/couverture/b23/RESULTAT-b23.md). Non tronquée, N = les montrés.
        if len(cands) <= n:
            tete = f"{len(cands)} candidat(s)" + (f", dont les {groupe} à égalité au meilleur score"
                                                  if n == groupe > CANDIDATS else "")
        elif sabotage() == "compte_candidats_rendu":
            tete = (f"{len(cands)} candidat(s), les {n} plus proches"
                    + (f", dont les {groupe} à égalité au meilleur score" if n == groupe > CANDIDATS else ""))
        else:
            tete = (f"les {n} candidats les plus proches" + (", tous à égalité au meilleur score" if n == groupe > CANDIDATS
                                                              else "") + ", d'autres ne sont pas montrés")
        lignes = ([sante[2]] if sante else []) + [tete + " (à lire avec lire_fiche) :"]
        lignes += [f"- [{c['id']}] {self._nom_liste(c['id'], c['intitule'])} | {c['etablissement']} | "
                   f"{c['commune']}" + (f" ({str(c['distance_km']).replace('.', ',')} km)" if c["distance_km"] else "")
                   + f" (score {c['score']})" for c in out]
        ailleurs = self._ailleurs(garde, hors)
        if ailleurs:
            lignes.append("À l'étranger, le même établissement propose aussi cette formation (une commune française ne "
                          "désigne pas ces campus), non comptée ci-dessus :")
            lignes += [f"- [{f['id']}] {self._nom_liste(f['id'], f['intitule'])} | {f['etablissement']} | "
                       f"{f['commune']}" for f in ailleurs[:AILLEURS_MAX]]
            if len(ailleurs) > AILLEURS_MAX:
                lignes.append(f"et {len(ailleurs) - AILLEURS_MAX} autres de ces établissements à l'étranger.")
            meta["ailleurs"] = [f["id"] for f in ailleurs]
        # T2 (CONTRAT-etape4, section 7) : des ex æquo coupés par la limite sont dits. Mesure du 26/09 (V-SAN-02) :
        # 13 PASS de Lille à score égal, 10 montrés, le PASS à 6 % (psup:36433) parmi les 3 non montrés.
        if len(cands) > n and cands[n - 1][0] == cands[n][0]:
            egaux = sum(1 for c in cands if c[0] == cands[n - 1][0])
            caches = egaux - sum(1 for c in cands[:n] if c[0] == cands[n - 1][0])
            lignes.append(f"{egaux} candidats ont le même score que le 10e, dont {caches} non montrés : pour les voir "
                          "tous, utilise chercher_formations avec des filtres (type, commune, intitulé).")
            meta["ex_aequo_caches"] = caches
        return self._avec_cs_voisins(Resultat(texte="\n".join(lignes),
                                              ids=[c["id"] for c in out] + [f["id"] for f in ailleurs[:AILLEURS_MAX]],
                                              meta=meta | {"candidats": out}), p.types, None, p.texte, voisins)

    def _ailleurs(self, garde: list, hors: list) -> list[dict]:
        """B240 : fiches à l'étranger, au score plein, d'un établissement (Paysage) dont une fiche est montrée au score
        plein ; triées par id. Vide sans commune (`hors` est vide)."""
        if not hors or sabotage() == "ailleurs_ignore":
            return []
        pleins = {self.paysage_de[f["id"]] for s, f, _, _ in garde if s >= 1.0 and f["id"] in self.paysage_de}
        return sorted((f for s, f in hors if s >= 1.0 and self.paysage_de[f["id"]] in pleins), key=lambda f: f["id"])

    def _las_sur_place(self, sante, distance, lieu: bool = True) -> str:
        """Lot PASS/LAS : un PASS cherché là où il n'y en a pas, mais où il y a des LAS (Poitiers, Strasbourg : leurs
        universités n'ont que des LAS). Archive F-HSAN-09 (v2f) : le modèle ne savait pas si Poitiers avait un PASS.
        M6a (relecture de la prod) : sans commune en paramètre, `distance` vaut 0 pour toute fiche et le compte était
        celui des 463 LAS de France, écrit « à cet endroit » (« PASS à Poitiers », mesure du 17/11). Le compte n'est dit
        que pour un lieu résolu. Levier `las_compte_national`."""
        if not sante or sante[0] != ["pass"]:
            return ""
        if not lieu and sabotage() != "las_compte_national":
            return ("Aucun PASS ne correspond à cette recherche ; des LAS (licences avec accès santé) peuvent exister au "
                    "même endroit : la même recherche avec « LAS », et la commune en paramètre pour un compte sur place.\n")
        n = sum(1 for f in self.index if f["type"] == "las" and distance(f) is not None)
        return (f"Aucun PASS à cet endroit, mais {n} LAS (licences avec accès santé) : la même recherche avec « LAS ».\n"
                if n else "")

    def _cs_trouve(self, texte: str) -> set[str] | None:
        """B26, M4 (go de Matteo 11929) : un texte qui nomme un certificat de spécialisation (règle `cs_demande` de B.1,
        la même que B.2 dans chercher_formations) ne garde que les fiches reliées à ce CS. Mesure du 08/10 (test
        d'accès) : « CS cybersécurité » rendait 10 masters et aucun CS, les 510 fiches « cybersécurité » étant à égalité.
        None sinon, et la recherche est celle d'avant ; hors de la v2i aussi."""
        from src.v2 import metiers as mt
        if not self.metiers_v06 or sabotage() == "cs_trouver_ignore":
            return None
        try:
            demande = mt.cs_demande(self.base.con, texte)
        except bc.FiltreInvalide:
            return None
        if not demande:
            return None
        return {r[0] for r in self.base.con.execute(
            f"SELECT DISTINCT de FROM lien_lu WHERE nature = 'releve_de' AND vers IN ({','.join('?' * len(demande[0]))})",
            demande[0])}

    def comparer(self, p: Comparer, etat=None) -> Resultat:
        ids = [i.strip().strip("[]") for i in p.ids]
        if len(set(ids)) != len(ids):
            raise bc.FiltreInvalide("identifiants en double")
        champs = list(p.champs or (COMPARER_DEFAUT if sabotage() == "comparer_sans_cout"
                                   else COMPARER_DEFAUT + COMPARER_COUT))
        for c in champs:
            if c not in self.notions_base:
                proches = difflib.get_close_matches(c, sorted(self.notions_base), n=5, cutoff=0.5)
                raise bc.FiltreInvalide(f"champ {c!r} inconnu ; champs proches : {proches}")
        from src.v2 import ecoles as ec                 # V3b, R1 du prix
        fiches = {}
        for i in ids:
            try:
                fiches[i] = sans_cout_voisin(bc.lire_fiche(self.base, i), self._indiscernables())   # R3, B699 (24/11)
            except bc.FiltreInvalide:
                raise bc.FiltreInvalide(f"formation {i!r} inconnue ; la retrouver avec trouver_formation") from None
        f = self.formats
        sources: list[str] = []
        lignes = ["Formations comparées :"] + _homonymes_marques([
            f"- [{i}] {self._nom_liste(i, fi['formation']['intitule'])} | {fi['formation']['etablissement']} | "
            f"{(fi['lieux'] or [{}])[0].get('commune')}" for i, fi in fiches.items()])
        valeurs = []
        mi_chemin = sabotage() == "comparer_a_mi_chemin"
        textes_cites: set[str] = set()      # R4 : le texte de la source d'un coût chiffré, une fois par fiche
        ligne_cout = False
        for c in champs:
            cles = sorted({k for fi in fiches.values() for k in fi["valeurs"] if notion(k) == c},
                          key=lambda k: -int(k.partition("@")[2] or 0))
            for cle in cles:
                session = cle.partition("@")[2]
                morceaux = []
                for i, fi in fiches.items():
                    v = fi["valeurs"].get(cle)
                    if c.startswith("cout") and ec.prix_ecole(self, i):          # R1 : un seul prix, celui de l'école
                        morceaux.append(f"[{i}] voir le prix de l'école ci-dessous")
                    elif v is None and c.startswith("cout.") and sabotage() != "comparer_cout_sans_objet":
                        morceaux.append(f"[{i}] " + self._cout_absent(fi, sources))
                    elif v is None:
                        a_la_notion = any(notion(k) == c for k in fi["valeurs"])
                        equivalent = None if mi_chemin or a_la_notion else self._equivalent_compare(c, fi, sources)
                        morceaux.append(f"[{i}] " + ("non publié pour cette session" if a_la_notion
                                                     else equivalent or "sans objet pour cette formation"))
                    elif v["statut"] != "disponible":
                        morceaux.append(f"[{i}] non disponible ({v.get('raison')})")
                    else:
                        texte = f"[{i}] {f._valeur_lisible(v)} ({v.get('millesime')}, " \
                                f"{f._renvoi(sources, v.get('source_id'))})"
                        source = fi["valeurs"].get("cout.texte_source")
                        if c.startswith("cout.") and not mi_chemin and i not in textes_cites and source is not None \
                                and source["statut"] == "disponible":
                            # R4 (G4-03) : la condition d'un montant est dans le texte de la source ; elle n'était
                            # citée que du côté sans chiffre (psup:25011, 20 747 euros, face à l'apprentissage gratuit).
                            texte += f", texte de la source : « {source['valeur']} »"
                            textes_cites.add(i)
                        morceaux.append(texte)
                        valeurs += _valeurs_structurees(i, {cle: v}, self.libelles)
                titre = (self.libelles.get(c) or c) + (f", session {session}" if session else "")
                lignes.append(f"- {titre} : " + " ; ".join(morceaux))
                ligne_cout = ligne_cout or c.startswith("cout.")
        # R4 (G4 N1, G5 N4) : aucune fiche n'a de montant comparable (fourchette seule, gratuité de l'apprenti, coût
        # non disponible), et comparer se taisait sur le coût alors que lire_fiche en dit quelque chose (efts
        # psup_app:24981 contre psup:25090 ; IEP psup:31214, 0 à 14 900 euros, contre psup:34465).
        if not mi_chemin and not ligne_cout and set(COMPARER_COUT) & set(champs) and any(
                notion(k) == "cout" or notion(k).startswith("cout.") for fi in fiches.values() for k in fi["valeurs"]):
            # Contre-relecture du 19/11 (F-13, F-14) : la ligne de coût générique contournait R1 ; une fiche d'école y
            # renvoie aussi au prix de l'école donné plus bas (dont « gratuit pour l'apprenti » d'abord, R2).
            lignes.append("- Coût : " + " ; ".join(
                f"[{i}] voir le prix de l'école ci-dessous" if ec.prix_ecole(self, i)
                else f"[{i}] " + self._cout_absent(fi, sources, resume=True) for i, fi in fiches.items()))
        # M7 (relecture de la prod) : une fiche qui ne porte aucun des chiffres comparés le dit, avec ce qu'elle porte.
        # Mesure du 17/11 : 1 399 fiches univ (SISE, Dauphine) recevaient une comparaison vide ou faite de « sans objet ».
        if sabotage() != "comparer_cout_sans_objet":
            for i, fi in fiches.items():
                if not any(notion(k) in champs for k in fi["valeurs"]):
                    portees = sorted({self.libelles.get(notion(k)) or notion(k) for k in fi["valeurs"]})
                    lignes.append(f"- [{i}] ne porte aucun des chiffres comparés ici"
                                  + (f" ; sa fiche porte : {', '.join(portees)} (lire_fiche)" if portees else "") + ".")
        if sources or mi_chemin:        # R4 (G8) : plus de « Sources : » suivi de rien
            lignes.append(f._legende(sources))
        texte = self._notes_las_et_reforme("\n".join(lignes), ids, None)
        return Resultat(texte=texte, valeurs=valeurs, ids=ids, meta={"champs": champs})

    # R4 : la notion qu'une fiche publie à la place de celle qu'on compare (G2-09 : « Candidats ayant postulé » « sans
    # objet » pour psup_app:36546, dont la fiche porte « Candidats (vœux) : 522 »).
    EQUIVALENTS_COMPARER = {"candidats_ont_postule": ("voeux_toutes_phases_bilan_final",)}

    def _equivalent_compare(self, champ: str, fi: dict, sources: list[str]) -> str | None:
        for autre in self.EQUIVALENTS_COMPARER.get(champ, ()):
            cles = sorted((k for k in fi["valeurs"] if notion(k) == autre), key=lambda k: -int(k.partition("@")[2] or 0))
            v = fi["valeurs"][cles[0]] if cles else None
            if v is not None and v["statut"] == "disponible":
                return (f"pas publié sous cette forme ; sa fiche publie : {(self.libelles.get(autre) or autre).lower()} "
                        f"{self.formats._valeur_lisible(v)} ({v.get('millesime')}, "
                        f"{self.formats._renvoi(sources, v.get('source_id'))})")
        return None

    def _designation(self, fid: str, intitule: str | None) -> str:
        """M6b, M6e, M6g (relecture de la prod) : l'intitulé d'une ligne de liste ou de comparaison, suivi de ce qui
        distingue la fiche quand l'intitulé ne le dit pas : la LAS, le bachelor d'école d'ingénieurs, la spécialité
        (option, voie, majeure, mention), l'apprentissage. Mesure du 17/11 sur la base servie (relecture-prod/M6.md) : 388
        LAS au nom exact d'une licence (Le Mans : « 15 places » lu pour la licence, qui en a 220), 75 bachelors rendus
        « école d'ingénieur », 3 799 fiches indiscernables dans une liste, 2 324 séparables par ces marques. Levier :
        `ligne_sans_type`."""
        f = self.par_id.get(fid)
        if f is None or sabotage() == "ligne_sans_type":
            return intitule or ""
        # Relecture R2 du 24/11 : le titre lisible (B572) vaut aussi dans les listes ; la marque du bachelor se juge sur lui.
        texte = intitule_lisible({"intitule": intitule or "", "type_libelle": f.get("type_libelle")})
        norme = f.get("intitule_norm") or ""
        if texte != (intitule or ""):
            norme = normaliser(texte)
        from src.v2 import ecoles as ec
        marques = [m for m in (ec.marque_delivre(self, fid),) if m]       # B571 : la délivrance en premier
        if f["type"] == "las" and not re.search(r"(las|l as|acces sante)", norme):
            marques.append("LAS : licence avec option accès santé")
        if f["type"] == "ecole_ingenieur" and "bachelor" in (f.get("type_libelle") or "").lower() \
                and "bachelor" not in norme:
            marques.append("bachelor d'école d'ingénieurs, bac + 3")
        sp = f.get("specialite")
        # La spécialité seulement si l'un de ses mots manque à l'intitulé (« voie ECG - Mathématiques approfondies + HGG »
        # sous « CPGE - ECG - Mathématiques approfondies + HGG » n'apporte rien).
        mots_sp = set(normaliser(re.sub(r"^\s*(voie|mention|majeure|option|sp[ée]cialit[ée])\s+", "", sp or "",
                                        flags=re.I)).split())
        if sp and not mots_sp <= set(norme.split()):
            marques.append(sp)
        if f["espace"] == "psup_app" and "apprentissage" not in norme:
            marques.append("en apprentissage")
        return texte + (f" ({' ; '.join(marques)})" if marques else "")

    def _notes_las_et_reforme(self, texte: str, ids: list[str], types: list[str] | None) -> str:
        """R3 (contre-relecture de la PR A, 18/11) : la marque LAS de la PR A n'allait pas jusqu'au bout. Le type
        « licence » rend aussi les LAS (`DEPLIAGE_TYPES`, voulu, 23/09) sans le dire (G2-04 : « "types": ["las",
        "licence"] » seul dans l'en-tête) ; une liste de PASS ou de LAS sortait sans la réforme annoncée pour 2027, que
        trouver_formation, lire_fiche et suites disent (G3-09 : les 13 PASS de Paris, places et taux 2025). Ajoute ces
        deux phrases, une fois chacune, après l'en-tête. Levier `las_a_mi_chemin`."""
        if sabotage() == "las_a_mi_chemin":
            return texte
        from src.v2 import sante as st
        types_lus = {self.par_id[i]["type"] for i in ids if i in self.par_id}
        notes = []
        if types and "licence" in types and "las" not in types:
            notes.append("Le type « licence » comprend aussi les LAS (licences avec option accès santé) : elles sont "
                         "marquées « LAS » dans la liste.")
        if types_lus & {"pass", "las"} and "rentrée 2027" not in texte:
            notes.append(st.note_reforme().strip())
        if not notes:
            return texte
        tete, _, reste = texte.partition("\n")
        return "\n".join([tete, *notes, reste]) if reste else "\n".join([tete, *notes])

    def _marque_borne(self, fid: str) -> str:
        """R3 : une fiche citée à une borne de fourchette dit qu'elle est une LAS quand son intitulé ne le dit pas
        (« de 16 % [psup:31962] à 100 % », Amiens, G2-04). Levier `las_a_mi_chemin`."""
        f = self.par_id.get(fid)
        if f is None or sabotage() == "las_a_mi_chemin" or f["type"] != "las" \
                or re.search(r"(las|l as|acces sante)", f.get("intitule_norm") or ""):
            return ""
        return " (LAS)"

    def _grouper_homonymes(self, b: bc.Base) -> dict[str, dict]:
        """R1 (contre-relecture de la PR A, 18/11) : les vrais homonymes, calculés une fois sur toute la base. Deux fiches
        sont homonymes quand tout ce qu'une ligne de liste en affiche est identique : intitulé avec ses marques
        (`_designation`), établissement, commune. Avant, la clé était le texte de la ligne coupé au premier « : » :
        « DN MADE - Espace - Spécialité : ... » et « BTS ... - Option A : ... » se coupaient dans l'intitulé (23 DN MADE
        sur 23 marqués à tort, G6 N1 ; Andrézieux, G1 N-1), et seule la liste affichée était lue (PSB à Paris, hors des 20
        premières, G5 N1). Mesure du 18/11 sur la base servie 0cf2d76283bc : 1 067 groupes, 2 564 fiches ; 1 036 groupes
        que ni le statut ni la sélectivité ne séparent, 31 séparés par la sélectivité, 222 dont chaque fiche a son propre
        lien officiel."""
        extra = {r[0]: (r[1], r[2]) for r in b.con.execute("SELECT id, selectivite, lien_officiel FROM formation")}
        # Relecture d'affichage V3b (18/11, point 3, S-09) : 8 licences CNAM INTEC disaient « rien ici ne les distingue »
        # pour 4 d'entre elles et « seule la sélectivité les distingue » pour les 4 autres, dans la même sortie. Deux
        # causes : depuis M4, une sélectivité que la source ne dit pas est vide, et un groupe {vide, sélective} faisait dire
        # « seule la sélectivité » aux unes et « rien » aux autres ; et le lieu « à vérifier » (M16), affiché sur la ligne,
        # n'entrait pas dans la comparaison. Désormais la comparaison porte sur ce que la ligne affiche : la sélectivité
        # dite et le lieu à vérifier.
        a_verifier = {r[0] for r in b.con.execute("SELECT id FROM lieu WHERE rang = 1 AND precision_geo = 'a_verifier'")}
        groupes: dict[tuple, list[str]] = {}
        for f in self.index:
            groupes.setdefault((self._designation(f["id"], f["intitule"]), f["etablissement"], f["commune"]),
                               []).append(f["id"])
        # B733 (ordre 2026-11-29-1626) : dans un groupe, le nom que Parcoursup donne à chaque fiche (etablissement_parcoursup,
        # intitule_parcoursup) départage les programmes d'une même école ; ceux qu'il sépare ne sont plus homonymes et leur
        # ligne dit ce nom (`marque_parcoursup`). Mesure du 29/11 sur la base 6c6761484548 (ref/b733-mesure-2026-11-29) :
        # 217 groupes hors masters, 194 séparés entièrement, 0 en partie, 23 pas du tout. Levier `homonyme_sans_parcoursup`.
        self._marques_parcoursup: dict[str, str] = {}
        if sabotage() != "homonyme_sans_parcoursup":
            separes: dict[tuple, list[str]] = {}
            for cle, ids in groupes.items():
                if len(ids) > 1:
                    noms = [self.par_id[i]["nom_parcoursup"] for i in ids]
                    for i in ids:
                        self._marques_parcoursup[i] = marque_parcoursup(self.par_id[i]["nom_parcoursup"], noms)
                for i in ids:
                    separes.setdefault((*cle, self.par_id[i]["nom_parcoursup"]), []).append(i)
            groupes = separes
        out: dict[str, dict] = {}
        for ids in groupes.values():
            if len(ids) < 2:
                continue
            selectivites = {extra[i][0] for i in ids}
            lieux = {i in a_verifier for i in ids}
            liens = [extra[i][1] for i in ids]
            signature = {i: (extra[i][0], i in a_verifier) for i in ids}
            for i in ids:
                out[i] = {"autres": len(ids) - 1,
                          "selectivite": extra[i][0] if len(selectivites) > 1 else None,
                          "selectivite_differe": len(selectivites) > 1, "lieu_differe": len(lieux) > 1,
                          "meme_ligne": sum(1 for j in ids if j != i and signature[j] == signature[i]),
                          "liens_propres": None not in liens and len(set(liens)) == len(liens)}
        return out

    def _marque_homonyme(self, fid: str) -> str:
        """R1 : la marque d'une fiche homonyme, qui dit ce qui la distingue quand la base le porte, et sinon le dit
        (« à distinguer par lire_fiche » renvoyait à un en-tête identique : Lannion, Rubika, IUT de Nantes)."""
        h = self._homonymes.get(fid)
        if h is None:
            return ""
        n = h["autres"]
        texte = f"homonyme : même nom, établissement et commune que {n} autre{'s' if n > 1 else ''} fiche" \
                + ("s" if n > 1 else "")
        chiffres = "chacune a ses chiffres" + (" et sa fiche officielle (lien dans lire_fiche)" if h["liens_propres"]
                                               else "")
        if sabotage() == "homonyme_avant":       # le texte d'avant le point 3
            if h["selectivite"]:
                return f" ({texte} ; seule la sélectivité les distingue, celle-ci : {h['selectivite']})"
            return f" ({texte} ; rien ici ne les distingue, {chiffres})"
        differe = [x for x, oui in (("la sélectivité dite", h["selectivite_differe"]),
                                    ("le lieu des cours", h["lieu_differe"])) if oui]
        if not differe:
            return f" ({texte} ; rien ici ne les distingue, {chiffres})"
        texte += " ; elles diffèrent par " + " et ".join(differe)
        if h["selectivite"]:
            texte += f", celle-ci : {h['selectivite']}"
        m = h["meme_ligne"]
        if m:
            texte += f" ; {m} {'autre a' if m == 1 else 'autres ont'} la même ligne que celle-ci"
        return f" ({texte} ; {chiffres})"

    def _indiscernables(self) -> set[str]:
        if getattr(self, "_couts_indiscernables", None) is None:
            self._couts_indiscernables = couts_indiscernables(self.base.con)
        return self._couts_indiscernables

    def _nom_liste(self, fid: str, intitule: str | None) -> str:
        """L'intitulé d'une ligne de liste (`_designation`) suivi de la marque d'homonymie (R1). Toutes les listes de
        fiches passent par elle : chercher_formations, comparer, trouver_formation, LAS secondaires. Levier :
        `homonyme_par_liste` rend la marque d'avant (clé coupée au premier « : », liste affichée seule)."""
        nom = self._designation(fid, intitule)
        if sabotage() == "homonyme_par_liste":
            return nom
        return nom + self._marques_parcoursup.get(fid, "") + self._marque_homonyme(fid)

    def _cout_absent(self, fi: dict, sources: list[str], resume: bool = False) -> str:
        """M7 (relecture de la prod) : une ligne de coût d'une fiche qui n'a pas ce montant dit l'état du coût que
        lire_fiche rend, jamais « sans objet » (lu « pas de frais » face à une école à 8 500 euros). Mesure du 17/11 sur
        la base servie (relecture-prod/M7.md) : 24 127 fiches, dont 11 554 au coût non disponible, 11 802 gratuites pour
        l'apprenti, 258 à fourchette, 513 au seul coût du cycle. Levier : `comparer_cout_sans_objet`."""
        vals = fi["valeurs"]
        cout = vals.get("cout")
        if cout is not None and cout["statut"] != "disponible":
            return f"non disponible ({cout.get('raison')})"
        # `resume` (R4) : la ligne « Coût » écrite quand aucune fiche n'a de montant comparable ; rien n'y est « sous
        # cette forme ». La fiche publie ses montants et son texte de source.
        prefixe = "" if resume else "pas publié sous cette forme ; "
        autres = [(k, v) for k, v in vals.items() if notion(k).startswith("cout.") and v["statut"] == "disponible"
                  and notion(k) != "cout.texte_source"]
        texte = vals.get("cout.texte_source")
        if resume and autres:
            bornes = {notion(k): v for k, v in autres if notion(k) in ("cout.fourchette_min_eur", "cout.fourchette_max_eur")}
            morceaux = []
            if len(bornes) == 2:
                bas, haut = bornes["cout.fourchette_min_eur"], bornes["cout.fourchette_max_eur"]
                morceaux.append(f"frais de scolarité de {_fr(bas['valeur'])} à {_fr(haut['valeur'])} euros selon "
                                f"l'Onisep, période non précisée par ces chiffres "
                                f"({self.formats._renvoi(sources, bas.get('source_id'))})")
                autres = [(k, v) for k, v in autres if notion(k) not in bornes]
            morceaux += [f"{(self.libelles.get(notion(k)) or k).lower()} {self.formats._valeur_lisible(v)} "
                         f"({self.formats._renvoi(sources, v.get('source_id'))})" for k, v in sorted(autres)]
            return "la fiche publie : " + " ; ".join(morceaux) + (
                f" ; texte de la source : « {texte['valeur']} »" if texte is not None and texte["statut"] == "disponible"
                else "")
        if texte is not None and texte["statut"] == "disponible":
            return (f"{prefixe}texte de la source : « {texte['valeur']} » "
                    f"({texte.get('millesime')}, {self.formats._renvoi(sources, texte.get('source_id'))})")
        if autres:
            return f"{prefixe}la fiche publie : " + " ; ".join(
                f"{(self.libelles.get(notion(k)) or k).lower()} {self.formats._valeur_lisible(v)} "
                f"({self.formats._renvoi(sources, v.get('source_id'))})" for k, v in sorted(autres))
        # R9 : « ma base » est un mot du moteur, pas de l'élève.
        return "coût non renseigné pour cette formation"

    def chercher_connaissance(self, p: ChercherConnaissance, etat=None, embed=None) -> Resultat:
        """Section 4 du CONTRAT-etape6. En mode mixte, l'embedding de la question vient de `embed` (client du fil) ;
        une panne de l'API d'embedding replie la recherche sur le lexical, sans échec du tour, et le trace (condition
        de Jarvis, 6 ter.2). Leviers : `embed_coupe` simule la panne ; `repli_absent` supprime le repli (règle 9)."""
        from src.v2 import connaissance as kn
        vecteur, repli = None, None
        if self.recherche == "mixte":
            try:
                if kn._sabotage() == "embed_coupe":
                    raise RuntimeError("API d'embedding coupée (sabotage embed_coupe)")
                if embed is None:
                    raise RuntimeError("aucun client d'embedding")
                vecteur = embed(p.question)
            except Exception as e:  # noqa: BLE001 - repli lexical tracé, le tour continue
                if kn._sabotage() == "repli_absent":
                    raise
                repli = f"{type(e).__name__}: {e}"[:200]
        t = self.corpus.chercher(p.question, p.theme, vecteur=vecteur)
        meta = {"sections": [s["id"] for s in t.sections], "rien_trouve": t.rien_trouve, "perimees": t.perimees,
                "mode": t.mode, "repli_lexical": repli, "termes": t.termes, "scores": t.scores,
                "config_index": self.corpus.config_index if t.mode == "mixte" else None}
        texte = self.corpus.rendu(t, p.theme)
        if self.metiers_v06:
            # Lot PASS/LAS, D-3 (RAPPORT.md de l'éclaireur, 10/10) : une question de règle sans formation reçoit les
            # règles de la chaîne (maillons 0 et 3), citables ; le corpus ne change pas.
            from src.v2 import sante as st
            r = st.regles_sans_formation(p.question, getattr(getattr(etat, "profil", None), "niveau_actuel", None))
            if r:
                texte += "\n\n" + r[0]
                meta.update(r[1])
        return Resultat(texte=texte, valeurs=self.corpus.valeurs(t.sections), ids=[], meta=meta)

    def mettre_a_jour_profil(self, p: MettreAJourProfil, etat=None) -> Resultat:
        code = self._commune(p.commune) if p.commune else None
        if etat is not None:
            etat.profil = etat.profil.fusionner(p, code)
            profil = etat.profil.pour_le_modele()
        else:
            profil = p.model_dump(exclude_none=True)
        return Resultat(texte="Profil enregistré : " + json.dumps(profil, ensure_ascii=False), meta={"profil": profil})


    # ── Étape 5 : mise à jour partielle du profil (E5-4) et zone visée (E5-2) ────────────────────
    def _maj_profil_e5(self, arguments, etat) -> Resultat:
        """Les champs valides sont enregistrés ; chaque champ refusé est rendu au modèle avec les valeurs admises les
        plus proches. Mesure du départ (CONTRAT-etape5, 1.4, V-SAN-12) : une commune homonyme faisait refuser tout
        l'appel, et les intérêts dits dans le même message étaient perdus."""
        try:
            args = json.loads(arguments) if isinstance(arguments, str) else (arguments or {})
            if isinstance(args, str):
                args = json.loads(args)
        except ValueError:
            return Resultat(texte="erreur : arguments illisibles (JSON attendu)", erreur="parametres_invalides")
        if not isinstance(args, dict):
            return Resultat(texte="erreur : arguments illisibles (objet JSON attendu)", erreur="parametres_invalides")
        schema = MettreAJourMemoire if getattr(self, "memoire", False) else MettreAJourProfilE5
        args = _objets_decodes(args, schema)
        refus: list[str] = []
        try:
            p = schema.model_validate(args)
        except ValidationError as e:
            if sabotage() == "appel_entier_refuse":
                return Resultat(texte=f"erreur : {_erreur_validation(e, schema)}", erreur="parametres_invalides")
            mauvais = {str(err["loc"][0]) for err in e.errors() if err["loc"]}
            refus.append(_erreur_validation(e, schema))
            p = schema.model_validate({k: v for k, v in args.items() if k not in mauvais})
        code = None
        if p.commune:
            try:
                code = self._commune(p.commune)
            except bc.FiltreInvalide as e:
                if sabotage() == "appel_entier_refuse":
                    return Resultat(texte=f"erreur : {e}", erreur="filtre_invalide")
                refus.append(f"commune non enregistrée : {e}")
                p = p.model_copy(update={"commune": None})
        zones = None
        if p.zone_visee and sabotage() != "zone_ignoree":
            zones = []
            for lieu in p.zone_visee:
                try:
                    zones.append(self._zone(lieu))
                except bc.FiltreInvalide as e:
                    refus.append(f"zone non enregistrée : {e}")
            zones = zones or None
        tour = getattr(etat, "tour_memoire", None) if etat is not None else None
        if getattr(self, "memoire", False) and tour is not None:
            # v2w (CONTRAT-memoire 5.5) : jugé contre le profil de départ, une case remplie est proposée, jamais écrite.
            from src.v2 import memoire as vm
            refus += vm.executer_profil(p, tour, etat, code, zones)
            profil = etat.profil.pour_le_modele()
        elif etat is not None:
            etat.profil = etat.profil.fusionner(p, code, zones)
            profil = etat.profil.pour_le_modele()
        else:
            profil = p.model_dump(exclude_none=True)
        texte = "Profil enregistré : " + json.dumps(profil, ensure_ascii=False)
        if refus:
            texte += "\nNon enregistré (le reste l'est) : " + " | ".join(refus)
        return Resultat(texte=texte, meta={"profil": profil, "refus": refus})

    def _ma_liste(self, arguments, etat) -> Resultat:
        """v2w : `ma_liste` (CONTRAT-memoire 5.5.5), offert seulement mémoire allumée et liste lue."""
        from src.v2 import memoire as vm
        try:
            args = json.loads(arguments) if isinstance(arguments, str) else (arguments or {})
            p = MaListe.model_validate(args)
        except ValueError as e:
            texte = _erreur_validation(e, MaListe) if isinstance(e, ValidationError) else "arguments illisibles (JSON attendu)"
            return Resultat(texte=f"erreur : {texte}", erreur="parametres_invalides")
        textes = vm.executer_liste(p, etat.tour_memoire, etat)
        return Resultat(texte=" | ".join(textes), meta={"liste_ajouts": list(etat.tour_memoire.liste_ajouts),
                                                         "liste_retraits": list(etat.tour_memoire.liste_retraits)})

    def _zone(self, lieu: str) -> dict:
        """Un lieu visé : une région (nom), un département (numéro) ou une commune (nom ou code INSEE)."""
        brut = lieu.strip()
        regions = {normaliser(r[0]): r[0] for r in self.base.con.execute("SELECT DISTINCT region FROM commune")
                   if r[0]}
        n = normaliser(re.sub(r"^(r[ée]gion|la r[ée]gion)\s+", "", brut, flags=re.I))
        if n in regions:
            return {"region": regions[n]}
        dep = re.sub(r"^(d[ée]partement|dep\.?)\s*", "", brut, flags=re.I).strip().upper()
        if re.fullmatch(r"\d{2,3}|2A|2B", dep):
            if self.base.con.execute("SELECT 1 FROM commune WHERE code_departement = ? LIMIT 1", (dep,)).fetchone():
                return {"departement": dep}
            raise bc.FiltreInvalide(f"département {dep!r} inconnu")
        try:
            code = self._commune(brut)
        except bc.FiltreInvalide as e:
            proches = difflib.get_close_matches(n, list(regions), n=3, cutoff=0.7)
            if proches:
                raise bc.FiltreInvalide(f"{e} ; régions proches : {[regions[x] for x in proches]}") from e
            raise
        nom = self.base.con.execute("SELECT nom FROM commune WHERE code_insee = ?", (code,)).fetchone()
        return {"commune": nom[0] if nom else brut, "code_insee": code}


def lexique_masters(b: bc.Base) -> dict[str, str]:
    """Mentions de master connues de la base (C4, v2g), forme normée -> libellé : les mentions nationales du fil des
    maths (noeuds diplome_national) et les mentions MonMaster des fiches. Mesure du 04/10 : 215 formes normées."""
    out = {}
    # La graphie de l'annexe (casse d'origine) d'abord, celle de MonMaster (capitales) seulement à défaut.
    for sql in ("SELECT libelle FROM noeud WHERE type_noeud = 'diplome_national' AND type_formation = 'master' "
                "ORDER BY libelle", "SELECT DISTINCT filiere FROM formation WHERE espace = 'mm' AND filiere IS NOT NULL "
                "ORDER BY filiere"):
        for (lib,) in b.con.execute(sql):
            if norme_libelle(lib):
                out.setdefault(norme_libelle(lib), lib)
    return out


def _objets_decodes(args: dict, schema: type[BaseModel]) -> dict:
    """GLM 5.3 envoie parfois un paramètre objet ou liste sous forme de chaîne JSON (« pres_de »: "{\"commune\": ...}",
    constaté au palier 0 du 25/09 : 4 appels refusés de suite sur F-R01). Une chaîne qui se lit comme un objet ou une
    liste JSON, pour un paramètre qui n'est pas une chaîne, est décodée ; tout le reste passe tel quel à Pydantic."""
    if not isinstance(args, dict):
        return args
    out = dict(args)
    for k, v in args.items():
        champ = schema.model_fields.get(k)
        if champ is None or not isinstance(v, str) or v.strip()[:1] not in ("{", "["):
            continue
        if champ.annotation in (str, str | None):
            continue
        try:
            out[k] = json.loads(v)
        except ValueError:
            pass
    return out


def marque_parcoursup(nom: tuple[str | None, str | None], groupe: list[tuple[str | None, str | None]]) -> str:
    """B733 : la marque d'une ligne de liste dont l'intitulé est partagé dans son établissement et sa commune (`groupe` :
    le nom Parcoursup de chaque fiche du groupe, elle comprise). Elle dit, mot pour mot, le ou les champs du nom
    Parcoursup (établissement, formation) qui diffèrent dans le groupe, jamais un nom découpé ni deviné ; rien quand rien
    ne diffère ou quand la fiche n'a pas de nom au catalogue. Seul endroit de la forme du rendu (décision de Jarvis du
    29/11 : une autre forme sera une retouche ici, pas de la donnée)."""
    champs = [k for k in (0, 1) if len({n[k] for n in groupe}) > 1]
    valeurs = [nom[k] for k in champs if nom[k]]
    return f" (sur Parcoursup : {' ; '.join(valeurs)})" if valeurs else ""


def ligne_nom_parcoursup(formation: dict) -> list[str]:
    """B733 : la ligne de `lire_fiche` qui dit le nom Parcoursup de la fiche, toujours quand le catalogue le donne."""
    nom = [x for x in (formation.get("etablissement_parcoursup"), formation.get("intitule_parcoursup")) if x]
    return [f"Nom sur Parcoursup : {' ; '.join(nom)}"] if nom else []


def _homonymes_marques(lignes: list[str]) -> list[str]:
    """Marque d'homonymie de la PR A, gardée pour le seul levier `homonyme_par_liste` (R1) : clé coupée au premier
    « : » de la ligne, liste affichée seule. Le chemin servi est `Outils._nom_liste`."""
    if sabotage() != "homonyme_par_liste":
        return lignes
    def cle(l: str) -> str:
        return re.sub(r"^- \[[^\]]+\] ", "", l).split(" : ", 1)[0]
    vus: dict[str, int] = {}
    for l in lignes:
        vus[cle(l)] = vus.get(cle(l), 0) + 1
    return [l.replace(" | ", " (homonyme d'une autre fiche de cette liste, à distinguer par lire_fiche) | ", 1)
            if vus[cle(l)] > 1 else l for l in lignes]


def _sans_pluriel(norme: str) -> str:
    """M11, G8-05 (relecture de la prod) : une mention normée sans la marque du pluriel de chaque mot de plus de 3 lettres.
    Mesure du 18/11 sur la base 0cf2d76283bc (docs/catalogue/revue/relecture-prod/M11.md) : sur 85 mentions de l'annexe
    comptées à zéro master, 12 se retrouvent ainsi (« Sciences politiques » contre SCIENCE POLITIQUE, 67 masters ; MEEF
    « pratique et ingénierie », 56) ; parmi les mentions de la base, une seule paire se confond, et c'est la même mention
    (DROIT et DROITS DES ESPACES ET DES ACTIVITES MARITIMES). « Ethnologie » contre ETHOLOGIE reste à zéro."""
    return " ".join(w[:-1] if len(w) > 3 and w[-1] in "SX" else w for w in norme.split())


def _contient(texte_norm: str, lecture: str) -> bool:
    """La lecture (une suite de mots normalisés) commence un mot du texte normalisé : « ciel » ne se trouve pas dans
    « distanciel », « kine » se trouve dans « kinesitherapie »."""
    return f" {lecture}" in f" {texte_norm}"


def voie_sante(texte: str | None) -> str | None:
    from src.v2 import sante as st
    return st.voie_demandee(texte)


def _fr(v) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v}".replace(".", ",")


def _ancien_bts(relation: str | None, diplome: str | None) -> str | None:
    """Lot insertion : le nom de l'ancien BTS d'une ligne de prédécesseur (le diplôme mesuré, avant sa relation entre
    parenthèses), sauf pour le SN d'un CIEL, dont le message de réécriture est inchangé (B17)."""
    if not relation or "BTS CIEL" in relation or not diplome:
        return None
    return diplome.split(" (", 1)[0]


def _diplomes(n) -> str:
    """« 1 diplômé », « 12 diplômés » (revue des 20 fiches du 17/11, Matteo 15637 : « 1 autres diplômés »)."""
    return f"{_fr(n)} diplômé" + ("" if float(n) == 1 else "s")


# Revue des 20 fiches du 17/11 (Matteo 15637) : une ligne InserSup sans aucun taux disait « diplômés sortis des études,
# suivis à 12 mois 12 diplômés », sans dire pourquoi il n'y a pas de taux. Mesure du 17/11 sur les 1 018 lignes InserSup
# des licences pro de la base du train : les 465 lignes sans taux ont toutes moins de 20 diplômés sortis, les 553 avec
# taux en ont toutes 20 ou plus. La règle de diffusion du ministère n'a pas été lue dans sa documentation (supposée
# d'après cette séparation) : la phrase dit le fait mesuré (moins de 20), pas une règle. Levier
# ORIENTIA_SABOTAGE_V2=insertion_sans_raison.
SEUIL_DIFFUSION_INSERSUP = 20


def _raison_sans_taux(lg: dict) -> str | None:
    if sabotage() == "insertion_sans_raison":
        return None
    if any(lg.get(col) is not None for col, _, u in INSERTION_RENDUE if u == "%"):
        return None
    e = lg.get("effectif_sortants")
    if e is not None and e < SEUIL_DIFFUSION_INSERSUP:
        # Relecture d'affichage V3b (18/11, point 1) : « effectif trop faible » est une cause que la source ne dit pas ;
        # le fait mesuré reste (moins de 20 sortis), la cause part.
        return f"taux non publié par le ministère ({_diplomes(e)} sortis des études, moins de {SEUIL_DIFFUSION_INSERSUP})"
    return "taux non publié par le ministère"


# Relecture d'affichage V3b, point 2 au grain de l'établissement (décision de Matteo 15782 du 18/11, option A, relayée par
# Jarvis) : la ligne InserSup d'une formation commence par trois parts entières qui font 100 sur les diplômés suivis
# (sortis + poursuivants), avec l'effectif ; les autres taux (6 et 18 mois) ne viennent qu'en vue détaillée, dits sur ceux
# qui ont arrêté leurs études. Mots alignés sur les écoles de la couche 1 (`src/v2/rendu_v3b.py`, branche
# feat/v3b-couche1-c3). Mesure du 18/11 sur la base du train (mesures/insertion_trois_parts.json de
# docs/catalogue/revue/relecture-v3b) : 8 163 fiches à taux à 12 mois, les deux effectifs présents sur toutes, nombre en
# emploi recalculé à 0,03 de l'entier au plus ; la poursuite est majoritaire sur 2 197 (licence 1 345). Levier
# `etablissement_taux_seul`.
MOITIE = "La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel."


def phrase_trois_parts(suivis: int, parts: list[int], de_qui: str = "") -> str:
    e, p, a = parts
    t = (f"Que deviennent les {_fr(suivis)} diplômés suivis{de_qui}, 12 mois après : {e} % ont "
         f"un emploi salarié en France ; {p} % continuent leurs études en France ; {a} % sont dans une autre situation que "
         "la source ne détaille pas")
    return t + (f". {MOITIE[:-1]}" if a >= 50 else "")


def parts_insersup(lg: dict) -> tuple[int, list[int]] | None:
    """(diplômés suivis, trois parts) d'une ligne InserSup qui porte son taux à 12 mois et ses deux effectifs ; sinon None."""
    # `effectifs_juxtaposes` (levier du 04/10) coupe aussi les parts : sans elles, sa falsification mord encore.
    if sabotage() in ("etablissement_taux_seul", "effectifs_juxtaposes"):
        return None
    deja = [lg.get(f"part_{k}") for k, _ in PARTS_NATIONALES]
    if None not in deja and lg.get("diplomes_suivis") is not None:      # secours : les parts déclarées par lire_fiche
        return int(lg["diplomes_suivis"]), [int(x) for x in deja]
    tx, s_, p_ = lg.get("taux_emploi_salarie_fr_12m"), lg.get("effectif_sortants"), lg.get("effectif_poursuivants")
    if tx is None or s_ is None or p_ is None:
        return None
    total = float(s_) + float(p_)
    if total <= 0:
        return None
    return int(total), trois_parts(round(float(tx) * float(s_) / 100), float(p_), total)


def valeurs_parts_insersup(lg: dict, fid: str, portee: str | None = None) -> list[dict]:
    """Les trois parts et l'effectif suivi d'une ligne InserSup, déclarés au vérificateur des chiffres comme lire_fiche les
    écrit ; vide sans parts. `lg` : la ligne (avec, si elle les a, dispositif, promotion, diplôme et source)."""
    tp = parts_insersup(lg)
    if tp is None:
        return []
    lib_ = f"({lg.get('dispositif', 'InserSup')}, promotion {lg.get('promotion')}, {lg.get('diplome')})"
    return ([{"valeur": float(x), "unite": "pct", "portee": portee, "id": fid, "cle": f"insertion.part_{k}",
              "source_id": lg.get("source_id"), "libelle": f"Insertion, diplômés suivis à 12 mois, {nom} {lib_}"}
             for (k, nom), x in zip(PARTS_NATIONALES, tp[1])]
            + [{"valeur": float(tp[0]), "unite": "effectif", "portee": portee, "id": fid, "cle": "insertion.diplomes_suivis",
                "source_id": lg.get("source_id"), "libelle": f"Insertion, diplômés suivis à 12 mois {lib_}"}])


def _chiffres_insertion(lg: dict, dire_sans_taux: bool = True, detail: bool = True) -> list[str]:
    tp = parts_insersup(lg)
    if tp is not None:
        suivis, parts = tp
        chiffres = [phrase_trois_parts(suivis, parts)]
        autres = [f"{lib.replace('taux d' + chr(39) + 'emploi salarié en France ', '')} {_fr(lg[col])} %"
                  for col, lib, u in INSERTION_RENDUE
                  if col in ("taux_emploi_salarie_fr_6m", "taux_emploi_salarie_fr_18m") and lg.get(col) is not None]
        if detail and autres:
            chiffres.append(f"sur les {_diplomes(lg['effectif_sortants'])} sortis des études seulement (ceux qui ont arrêté "
                            "leurs études), taux d'emploi salarié en France " + ", ".join(autres))
        if lg.get("salaire_median_net_12m_eur") is not None:
            chiffres.append(f"salaire net mensuel médian à 12 mois {_fr(lg['salaire_median_net_12m_eur'])} euros (salariés)")
        return chiffres
    return _chiffres_insertion_avant(lg, dire_sans_taux)


# M1 (ordre 2026-12-03-1124) : libellés des nombres écrits par les phrases d'insertion, pour le vérificateur.
LIBELLES_M1 = {
    "taux_emploi_salarie_fr_12m": "taux d'emploi salarié en France à 12 mois, de ceux qui ont arrêté leurs études",
    "diplomes_suivis": "diplômés suivis à 12 mois",
    "effectif_sortants": "diplômés sortis des études, suivis à 12 mois",
    "en_emploi_salarie_fr": "diplômés sortis des études en emploi salarié en France à 12 mois",
    "effectif_poursuivants": "diplômés qui poursuivent leurs études",
    "poursuite_sur_10": "diplômés suivis qui poursuivent leurs études, sur 10",
    "taux_emploi_12m": "taux d'emploi à 12 mois, de ceux qui arrêtent leurs études",
    "taux_poursuite_etudes": "poursuite d'études, redoublement compris",
}


def corps_insertion_m1(ph: dict, lg: dict, detail: bool) -> str:
    """La ligne d'insertion de `lire_fiche` après son en-tête : les phrases M1 (phrase, précision, périmètre) mot pour mot,
    puis, en vue détaillée, les taux à 6 et 18 mois, et le salaire, comme avant."""
    autres = [f"{lib.replace('taux d' + chr(39) + 'emploi salarié en France ', '')} {_fr(lg[col])} %"
              for col, lib, u in INSERTION_RENDUE
              if col in ("taux_emploi_salarie_fr_6m", "taux_emploi_salarie_fr_18m") and lg.get(col) is not None]
    plus = []
    if detail and lg.get("dispositif") == "InserJeunes" and lg.get("taux_emploi_6m") is not None:
        plus.append(f"taux d'emploi à 6 mois, de ceux qui arrêtent leurs études, {_fr(lg['taux_emploi_6m'])} %")
    if detail and autres and lg.get("effectif_sortants"):
        n_s = m1._n(lg["effectif_sortants"])
        plus.append(f"sur les {m1.effectif(n_s)} diplômé{'' if n_s == 1 else 's'} sortis des études seulement (ceux qui ont arrêté leurs "
                    "études), taux d'emploi salarié en France " + ", ".join(autres))
    if lg.get("salaire_median_net_12m_eur") is not None:
        plus.append(f"salaire net mensuel médian à 12 mois {_fr(lg['salaire_median_net_12m_eur'])} euros (salariés)")
    return " ".join(m1.textes(ph)) + (" En plus : " + " ; ".join(plus) + "." if plus else "")


def valeurs_insertion_m1(ph: dict, lg: dict, fid: str, portee: str | None, corps: str) -> list[dict]:
    """Les nombres écrits par les phrases M1, déclarés au vérificateur ; la valeur des sortis porte la ligne entière
    (`texte_m1`), que le secours écrit telle quelle (`pipeline._insertion_a_paire`)."""
    lib_ = f"({lg.get('dispositif', 'InserSup')}, promotion {lg.get('promotion')}, {lg.get('diplome')})"
    out = [{"valeur": float(v), "unite": u, "portee": portee, "id": fid, "cle": f"insertion.{cle}",
            "source_id": lg.get("source_id"), "libelle": f"Insertion, {LIBELLES_M1[cle]} {lib_}"}
           for cle, (v, u) in ph["ecrits"].items()]
    # Cas « tous poursuivent » : aucun nombre écrit, rien à déclarer ; le secours n'a alors pas de ligne d'insertion.
    porteuse = next((v for v in out if v["cle"] == "insertion.effectif_sortants"), out[0] if out else None)
    if porteuse is not None:
        porteuse["texte_m1"] = corps
    return out


def valeurs_national_m1(ph: dict, fid: str, n: dict) -> list[dict]:
    """Les nombres écrits par la phrase nationale, déclarés avec la portée nationale (le vérificateur exige alors que la
    phrase de Claire dise « national ») ; la première porte la ligne entière (`ligne_m1`), que le secours écrit telle
    quelle (`pipeline._chiffres_du_secours`)."""
    out = [{"valeur": float(v), "unite": u, "id": fid, "cle": f"insertion_nationale.{cle}", "source_id": n["source_id"],
            "portee": "nationale", "libelle": f"Diplômés de la mention en France, {LIBELLES_M1[cle]} (chiffre national)"}
           for cle, (v, u) in ph["ecrits"].items()]
    if out:
        quand = f"promotion {n['millesime']}" if n.get("millesime") else "InserSup"
        out[0]["ligne_m1"] = f"{ENTETE_NATIONAL} (InserSup, {quand}) : " + " ".join(m1.textes(ph))
    return out


def _chiffres_insertion_avant(lg: dict, dire_sans_taux: bool = True) -> list[str]:
    """Chiffres d'une ligne d'insertion. Sortants et poursuivants sont deux populations disjointes (contrat débouchés,
    population « hors poursuivants » ; Polytechnique : 22 sortants pour 521 poursuivants) : juxtaposés, le modèle
    écrivait « 36 sortis, dont 11 qui poursuivent » (3 réponses sur 3, results/demo/2026-10-04-reserve/LECTURE.md).
    Libellé accepté par Matteo (11372). `dire_sans_taux` : faux pour un master du fil, dont la portée le dit déjà
    (« taux non diffusé par la source », `_portee_insertion_master`)."""
    paire = (lg.get("effectif_sortants") is not None and lg.get("effectif_poursuivants") is not None
             and sabotage() != "effectifs_juxtaposes")
    chiffres = [f"{lib} {_fr(lg[col])} {u}" for col, lib, u in INSERTION_RENDUE
                if lg.get(col) is not None and not (paire and col in ("effectif_sortants", "effectif_poursuivants"))]
    if paire:
        p = lg["effectif_poursuivants"]
        un = float(p) == 1
        chiffres.append(f"{_diplomes(lg['effectif_sortants'])} sortis des études, sur lesquels porte le taux "
                        f"d'emploi ; {_fr(p)} {'autre diplômé a' if un else 'autres diplômés ont'} poursuivi "
                        f"{'ses' if un else 'leurs'} études et ne {'compte' if un else 'comptent'} pas dans ce taux")
    raison = _raison_sans_taux(lg) if (chiffres and dire_sans_taux) else None
    if raison:
        chiffres.append(raison)
    return chiffres


# Relecture d'affichage V3b (18/11, point 2, S-13 ; accord de Jarvis du 18/11, règle de Matteo 15704 pour les écoles
# appliquée à la même source) : le bloc national d'InserSup montrait « Emploi salarié en France à 12 mois : 72,61 % », taux
# dont le dénominateur est les seuls sortis des études (471, contre 1 536 qui poursuivent : brut InserSup, ligne
# « National » de la licence Sciences de l'éducation, nb_sortants_en_emploi_sal_fr_12 = 342). Lu seul, il fait croire que
# 72 % des diplômés travaillent ; 17 % le font. Le bloc dit désormais trois parts entières qui font 100, sur les diplômés
# suivis (sortis + poursuivants : la source ne publie pas d'autre effectif). Le nombre en emploi est recalculé (taux x
# sortis) : écart à l'entier de 0,114 au plus sur les 9 594 fiches du train (mesures/insertion_trois_parts.json de
# docs/catalogue/revue/relecture-v3b). Levier `national_taux_seul`.
NATIONAUX = ("insertion_nationale_emploi_salarie_fr", "insertion_nationale_sortants", "insertion_nationale_poursuivants")
PARTS_NATIONALES = (("emploi_salarie_fr", "en emploi salarié en France"), ("poursuite", "poursuivent leurs études"),
                    ("autre", "dans une autre situation"))


def trois_parts(emploi: float, poursuite: float, total: float) -> list[int]:
    """Parts entières qui font 100 (plus grand reste) ; `total` > 0."""
    brut = [100 * emploi / total, 100 * poursuite / total, 100 * (total - emploi - poursuite) / total]
    ent = [int(x) for x in brut]
    for k in sorted(range(3), key=lambda k: -(brut[k] - ent[k]))[:100 - sum(ent)]:
        ent[k] += 1
    return ent


def parts_nationales(valeurs: dict) -> dict | None:
    """Le bloc national d'une fiche, en trois parts ; None si la fiche n'en porte aucune valeur ; `parts` vide si une des
    trois manque (le taux n'est jamais dit seul)."""
    lu = {notion(k): v for k, v in valeurs.items() if notion(k) in NATIONAUX}
    if not lu:
        return None
    dispo = {k: v for k, v in lu.items() if v.get("statut") == "disponible" and v.get("valeur") is not None}
    un = next(iter(dispo.values()), next(iter(lu.values())))
    out = {"source_id": un.get("source_id"), "millesime": un.get("millesime"), "parts": [], "suivis": None}
    if len(dispo) == 3:
        sortis, poursuite = float(dispo[NATIONAUX[1]]["valeur"]), float(dispo[NATIONAUX[2]]["valeur"])
        emploi = round(float(dispo[NATIONAUX[0]]["valeur"]) * sortis / 100)
        if sortis + poursuite > 0:
            out["parts"] = trois_parts(emploi, poursuite, sortis + poursuite)
            out["suivis"] = int(sortis + poursuite)
    return out


ENTETE_NATIONAL = "Chiffre national de la mention, pas celui de cette formation"


def _ligne_nationale(n: dict, renvoi: str, ph: dict | None = None) -> str:
    quand = f"promotion {n['millesime']}, " if n.get("millesime") else ""
    if ph is not None:                                   # M1 : les phrases de la fabrique, mot pour mot
        return f"- {ENTETE_NATIONAL} (InserSup, {quand}{renvoi}) : " + " ".join(m1.textes(ph))
    if not n["parts"]:
        return ("- Que deviennent les diplômés de cette mention en France, 12 mois après (chiffre national) : non disponible "
                "(la source ne publie pas les trois effectifs qui permettent de le dire)")
    return (f"- Chiffre national de la mention, pas celui de cette formation (InserSup, {quand}{renvoi}) : "
            + phrase_trois_parts(n["suivis"], n["parts"], " de cette mention en France"))


def _portee_insertion_master(lg: dict) -> str:
    """v2g : portée d'une ligne InserSup de master (contrat débouchés 11.5 point 4, libellé retouché par Matteo, 11263).
    La ligne est au grain mention x établissement, jamais celui du parcours. Sans taux publié, le dire : le modèle n'a
    sinon que des effectifs et rien qui nomme l'absence (mesure du 04/10 : 35 des 172 masters du fil)."""
    if sabotage() == "portee_insertion_absente":
        return ""
    portee = (f". Ce chiffre concerne l'ensemble des diplômés du master {lg['diplome']} de {lg['etablissement']}, "
              "toutes spécialités confondues")
    if not any(lg.get(col) is not None for col, _, u in INSERTION_RENDUE if u == "%"):
        # Lot v2 : une ligne de la promotion 2022 ne porte que le salaire (les taux sont ceux de la promotion courante).
        portee += (" ; seul le salaire est repris de cette promotion" if lg.get("salaire_median_net_12m_eur") is not None
                   else " ; taux non diffusé par la source")
    return portee


def _valeurs_structurees(id_: str, valeurs: dict, libelles: dict | None = None) -> list[dict]:
    """Valeurs chiffrées vérifiables (pct, eur, places, effectif) d'un dictionnaire de valeurs rendu au modèle, avec
    la portée et le libellé de leur notion (vérificateur de libellé, CONTRAT-etape4, section 6.1)."""
    out = []
    for cle, v in valeurs.items():
        u = UNITE_VERIF.get(v.get("unite"))
        if u and v.get("statut") == "disponible" and isinstance(v.get("valeur"), (int, float)) \
                and not isinstance(v.get("valeur"), bool):
            out.append({"valeur": float(v["valeur"]), "unite": u, "id": id_, "cle": cle, "source_id": v.get("source_id"),
                        "portee": v.get("portee"), "libelle": (libelles or {}).get(notion(cle), "")})
    return out
