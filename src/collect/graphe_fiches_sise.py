"""Fiches neuves du milieu des études nées de SISE : licences pro, L3 et M2 sans fiche d'ancrage (vague 2, ordre
2026-11-16-1340).

Conception : docs/catalogue/CONCEPTION-V2-milieu-des-etudes.md, sections 3, 4 (choix 2 = A : espace `univ` élargi,
attribut `nature`) et 7. Posées APRÈS toutes les étapes du graphe et après le lot Dauphine, comme les fiches du site :
aucune étape nationale ne les voit. Rangées comme les fiches du site (poste `dom:site:universite`, affichage à relire),
trouvées par la recherche des outils par leur année, le domaine de leur clé (`domaine_cle_site`) et leur lieu (F1 du lot
Dauphine), sans changement du moteur.

Ce qui est posé, et rien d'autre : la fiche (intitulé SISE, établissement, UAI), son lieu (commune d'implantation SISE,
sinon de l'établissement), son nœud (`annee`, `nature` = sise, `selon` = l'établissement), ses identifiants (UAI,
Paysage, codes SISE, clé SISE), le domaine de sa clé quand il se calcule (secteur disciplinaire SISE, même chemin que
le lot Dauphine), et un lien vers son nœud d'inscrits. Jamais une capacité, une condition d'entrée ou une alternance :
SISE ne les publie pas.

Une fiche par clé :
- licence pro : (Paysage, code de diplôme SISE), toutes les lignes de la clé additionnées, sauf si une licence pro de
  la base (Parcoursup) de même mention normée sert dans le même département (mesure du 16/11 : les 4 licences pro de
  Parcoursup avaient chacune leur jumelle née de SISE) ;
- M2 : (Paysage, type, mention normée) qu'aucune fiche de la base n'ancre (`AnneesOuvertes.servies`), ET qu'aucun master
  de la base (MonMaster) de même mention normée ne sert dans le même département (co-accréditation, autre identifiant
  Paysage d'une composante, mention tronquée dans un nœud dn:).
- L3 : AUCUNE fiche. Relecture du 16/11 (docs/catalogue/relecture/RELECTURE-doublons-sise.md, graine 20261116) :
  26 des 30 L3 tirées doublaient une licence déjà en base (portail Parcoursup, mention écrite autrement, autre
  identifiant Paysage, autre site de la même université) ; une L3 est une année d'une licence, pas une entrée.
  Même relecture pour les M2 : 8 sur 30, tous des co-accréditations, que le filtre par département retire.

Leviers de falsification (jamais en usage normal), ORIENTIA_SABOTAGE_FICHES_SISE = fiche_sans_cle (aucune clé SISE),
fiche_avec_capacite (une capacité posée) font refuser la construction par T-SISE-FICHE ; l3_creee (les L3 sont
créées), m2_coaccredite et lp_double (le filtre du département est levé), exclusion_ignoree (la liste
data/reference/sise_fiches_exclues.csv n'est pas lue) par T-SISE-DOUBLON.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from src.collect import sites_universite as su
from src.collect.graphe_annees_ouvertes import MILLESIME, SOURCE
from src.collect.insertion import ORDRE_PROMOS, CalculInsertion, norme_libelle

REGLE = "sise_fiches_neuves"
# Insertion d'une licence pro neuve : la ligne InserSup du même établissement (Paysage, actuel ou non) et du même code de
# diplôme SISE, exacte par construction ; une seule ligne de la promotion la plus récente, sinon rien (refus compté).
REGLE_INSERTION = "sise_lp_insersup"
POPULATION = "diplômés sortants, ensemble (genre, nationalité, régime d'inscription)"
NATURE = "sise"
SABOTAGES = ("fiche_sans_cle", "fiche_avec_capacite", "libelle_entree", "l3_creee", "m2_coaccredite", "lp_double", "exclusion_ignoree",
             "lp_annee_l3")
# Doublons probables relus à la main, retirés un par un avec motif (relecture du 16/11, décision de Jarvis par délégation).
EXCLUSIONS = Path(__file__).resolve().parents[2] / "data" / "reference" / "sise_fiches_exclues.csv"


def exclusions(chemin: Path = EXCLUSIONS) -> set[str]:
    with open(chemin, encoding="utf-8") as f:
        lignes = list(csv.DictReader(f, delimiter=";"))
    for x in lignes:
        if not (x["cle_sise"] and x["motif"] and x["relecture"] and x["decide_par"]):
            raise ValueError(f"sise_fiches_exclues.csv : ligne sans clé, motif, relecture ou décideur : {x}")
    return {x["cle_sise"] for x in lignes}
INDICATEUR_INSCRITS = {"licence_pro": "inscrits_lp", "L3": "inscrits_l3", "M2": "inscrits_m2"}


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_FICHES_SISE") or None
    if s is not None and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_FICHES_SISE={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


def forme(texte: str | None) -> str:
    """Mention normée, au pluriel près (« Analyse et politique économiques » contre « ... économique » : 14 M2 jumelles
    d'un master de la base au second tirage du 16/11 n'étaient séparées que par un S final)."""
    return " ".join(w[:-1] if len(w) > 3 and w.endswith(("S", "X")) else w for w in norme_libelle(texte).split())


def masters_par_departement(formations: list[dict], lieux: list[dict]) -> set[tuple[str, str]]:
    """(département, mention normée) des masters de la base (MonMaster, intitulé « MENTION - parcours »)."""
    deps: dict[str, set] = defaultdict(set)
    for l in lieux:
        if l.get("code_departement"):
            deps[l["id"]].add(str(l["code_departement"]))
    return {(d, forme(f["intitule"].split(" - ")[0])) for f in formations
            if f.get("espace") == "mm" for d in deps.get(f["id"], ())}


def lp_par_departement(formations: list[dict], lieux: list[dict]) -> set[tuple[str, str]]:
    """(département, mention normée) des licences pro de la base (Parcoursup : « Licence professionnelle - [En
    apprentissage - ] MENTION [parcours] » ; chaque segment après le premier compte comme mention possible)."""
    deps: dict[str, set] = defaultdict(set)
    for l in lieux:
        if l.get("code_departement"):
            deps[l["id"]].add(str(l["code_departement"]))
    return {(d, forme(seg)) for f in formations
            if f.get("espace") != "univ" and f.get("type_libelle") == "Licence professionnelle"
            for seg in f["intitule"].split(" - ")[1:] for d in deps.get(f["id"], ())}


def _entier(texte) -> int | None:
    try:
        return int(float(str(texte).replace(",", ".")))
    except (TypeError, ValueError):
        return None


def _dep(code: str | None) -> str | None:
    """Code département SISE (« D037 », « D971 ») au format de la base (« 37 », « 971 »)."""
    if not code:
        return None
    c = code[1:] if code.startswith("D") else code
    return c[1:] if len(c) == 3 and c.startswith("0") else c


def id_fiche(cle: str) -> str:
    return "univ:s" + hashlib.sha256(cle.encode("utf-8")).hexdigest()[:11]


class FichesSise:
    def __init__(self, constructeur, formations: list[dict], lieux: list[dict], sise: list[dict], centres: dict,
                 affichage_sise: dict, inclusion, servies: set, valeurs: list[dict] | None = None,
                 insersup: list[dict] | None = None) -> None:
        self.c, self.g = constructeur, constructeur.g
        self.formations, self.lieux = formations, lieux
        self.centres, self.affichage_sise, self.inclusion = centres, affichage_sise, inclusion
        self.servies = servies
        self.valeurs = valeurs if valeurs is not None else []
        self.insersup: dict[tuple, list[dict]] = defaultdict(list)
        for x in insersup or []:
            if (x.get("type_diplome_long") or "").startswith("Licence professionnelle"):
                for p in {x.get("id_paysage"), x.get("id_paysage_actuel")} - {None, ""}:
                    self.insersup[(p, x.get("diplome"))].append(x)
        # Nom du département par son code, lu sur les lieux déjà en base (le référentiel des communes n'a que le code ;
        # sans lui l'en-tête d'une fiche affichait « Brive-la-Gaillarde (None) », relevé du 16/11).
        self.noms_departement = {l["code_departement"]: l["departement"] for l in lieux
                                 if l.get("code_departement") and l.get("departement")}
        self.sabotage = sabotage()
        self.comptes: Counter = Counter()
        self.groupes: dict[tuple, list[dict]] = defaultdict(list)
        self.masters_base = masters_par_departement(formations, lieux)
        self.lp_base = lp_par_departement(formations, lieux)
        for r in sise:
            t, n = r["typ_diplome_lib"], r["niveau_lib"]
            p = r.get("etablissement_id_paysage")
            if not p:
                continue
            if t.startswith("Licence professionnelle"):
                self.groupes[("licence_pro", p, r["diplom"])].append(r)
            elif t == "Licence LMD" and n == "3ème année" and self.sabotage == "l3_creee":
                k = (p, "licence", norme_libelle(r["libelle_intitule_1"]))
                if k not in self.servies:
                    self.groupes[("L3",) + k].append(r)
            elif t == "Master LMD" and n == "2ème année":
                k = (p, "master", norme_libelle(r["libelle_intitule_1"]))
                if k not in self.servies:
                    self.groupes[("M2",) + k].append(r)

        exclues = set() if self.sabotage == "exclusion_ignoree" else exclusions()
        for cle in [k for k in self.groupes if "|".join(k) in exclues]:
            del self.groupes[cle]
            self.comptes[f"{cle[0]}:non créée, exclue après relecture (sise_fiches_exclues.csv)"] += 1
        for cle in [k for k in self.groupes if k[0] == "licence_pro"]:
            lignes = self.groupes[cle]
            deps = {d for x in lignes for d in self._departements(x)}
            mention = forme(lignes[0]["libelle_intitule_1"])
            if self.sabotage != "lp_double" and any((d, mention) in self.lp_base for d in deps):
                del self.groupes[cle]
                self.comptes["licence_pro:non créée, licence pro de même mention en base dans le département"] += 1
        for cle in [k for k in self.groupes if k[0] == "M2"]:
            deps = {d for x in self.groupes[cle] for d in self._departements(x)}
            if self.sabotage != "m2_coaccredite" and any((d, forme(cle[3])) in self.masters_base for d in deps):
                del self.groupes[cle]
                self.comptes["M2:non créée, master de même mention en base dans le département"] += 1

    def _departements(self, r: dict) -> set[str]:
        out = {_dep(r.get("etablissement_id_departement"))}
        for code in (r.get("implantation_code_commune"), r.get("etablissement_code_commune")):
            # Code INSEE de la commune : département sur 3 caractères outre-mer (97x), sur 2 sinon (2A, 2B compris).
            if code:
                out.add(code[:3] if code.startswith("97") else code[:2])
        return out - {None, ""}

    def _domaine(self, lignes: list[dict]) -> tuple[str | None, str]:
        """Domaine de la clé par le secteur disciplinaire SISE (même chemin que le lot Dauphine) ; None si les lignes ne
        portent pas un secteur unique, compté, jamais deviné."""
        secteurs = {(r.get("sect_disciplinaire"), r.get("sect_disciplinaire_lib"), r.get("discipline")) for r in lignes}
        if len(secteurs) != 1:
            return None, "secteurs multiples"
        code, sect_lib, disc = secteurs.pop()
        dom = self.inclusion.domaine_master(sect_lib)
        if dom == "sise":
            dom = self.affichage_sise.get(("sect", code)) or self.affichage_sise.get(("disc", disc))
        return (dom, f"secteur SISE {code} ({sect_lib})") if dom else (None, f"secteur SISE {code} sans domaine")

    def _lieu(self, id_: str, r: dict) -> None:
        code = r.get("implantation_code_commune") or r.get("etablissement_code_commune")
        # Paris, Lyon, Marseille : SISE donne l'arrondissement (751xx, 6938x, 132xx), le référentiel des communes la commune
        # (mesure du 16/11 : 1 573 lignes SISE sur un code d'arrondissement absent du référentiel).
        arrondissement = None
        for prefixe, commune in (("751", "75056"), ("6938", "69123"), ("132", "13055")):
            if code and code.startswith(prefixe) and code not in self.centres:
                arrondissement, code = code, commune
                break
        c = self.centres.get(code)
        if c:
            lon, lat = c["centre"]["coordinates"]
            self.lieux.append({"id": id_, "rang": 1, "libelle": r["etablissement_lib"], "commune": c["nom"],
                               "code_insee": code, "arrondissement": arrondissement,
                               "code_departement": c.get("codeDepartement"),
                               "departement": self.noms_departement.get(c.get("codeDepartement")), "region": r.get("etablissement_region"),
                               "academie": r.get("etablissement_academie"), "lat": lat, "lon": lon,
                               "precision_geo": "commune", "source_id": "geo_api_communes"})
        else:
            self.lieux.append({"id": id_, "rang": 1, "libelle": r["etablissement_lib"],
                               "commune": r.get("etablissement_commune"), "code_insee": None, "arrondissement": None,
                               "code_departement": _dep(r.get("etablissement_id_departement")),
                               "departement": self.noms_departement.get(_dep(r.get("etablissement_id_departement"))),
                               "region": r.get("etablissement_region"), "academie": r.get("etablissement_academie"),
                               "lat": None, "lon": None, "precision_geo": "non_disponible", "source_id": SOURCE})
            self.comptes["lieu sans commune géolocalisée"] += 1

    def construire(self) -> None:
        version = self.c.version(REGLE)
        for cle, lignes in sorted(self.groupes.items()):
            sorte = cle[0]
            r = lignes[0]
            paysage = cle[1]
            codes = sorted({x["diplom"] for x in lignes})
            id_ = id_fiche("|".join(cle))
            lib = r["libelle_intitule_1"] + (f" - {r['libelle_intitule_2']}" if r.get("libelle_intitule_2") else "")
            # Une licence pro est une formation à part, pas la 3e année d'une licence (Matteo 15610, 17/11) : son année
            # de graphe est « LP », que le moteur ne range pas avec les années d'une licence (T-LP-A-PART).
            type_, type_lib, annee = {"licence_pro": ("autre", "Licence professionnelle",
                                                      "L3" if self.sabotage == "lp_annee_l3" else "LP"),
                                      "L3": ("licence", "Licence", "L3"), "M2": ("master", "Master", "M2")}[sorte]
            # L'intitulé nomme l'année ; il ne dit jamais qu'on peut y entrer (Matteo, relayé par Jarvis le 16/11 : des
            # inscrits prouvent que l'année existe, pas qu'on y entre depuis une autre formation). T-SISE-LIBELLE.
            nom_annee = {"L3": "3e année (L3)", "M2": "2e année (M2)"}.get(sorte)
            dom, regle_dom = self._domaine(lignes)
            self.comptes[f"{sorte}:domaine " + ("calculé" if dom else "non calculé")] += 1
            self.formations.append({
                "id": id_, "espace": "univ", "identifiant_source": f"sise:{'|'.join(cle[1:])}",
                "intitule": intitule_sise(type_lib, lib, None if sorte == "licence_pro" else nom_annee),
                "etablissement": r["etablissement_lib"], "uai": r.get("etablissement_id_uai"), "statut": "Public",
                "statut_detaille": None, "type": type_, "type_libelle": type_lib, "filiere": r["libelle_intitule_1"],
                "specialite": r.get("libelle_intitule_2") or None, "apprentissage": 0, "selectivite": None,
                "domaine": su.DOMAINE, "domaine_regle": f"SISE:{dom or 'non calculé'} par {regle_dom}",
                "region_academique": None, "lien_officiel": None, "derniere_session": "-"})
            self._lieu(id_, r)
            if self.sabotage == "libelle_entree":
                self.formations[-1]["intitule"] += " : entrée possible"
            self.g.ajouter_noeud(id_, "formation", self.formations[-1]["intitule"], REGLE, type_formation=type_,
                                 formation_id=id_, attributs={"selon": r["etablissement_lib"], "annee": annee,
                                                              "nature": NATURE, "annee_universitaire": MILLESIME})
            self.g.ajouter_identifiant(id_, "uai", r.get("etablissement_id_uai"), SOURCE)
            self.g.ajouter_identifiant(id_, "paysage", paysage, SOURCE)
            for code in codes:
                self.g.ajouter_identifiant(id_, "sise_diplome", code, SOURCE)
            if self.sabotage != "fiche_sans_cle":
                self.g.ajouter_identifiant(id_, "cle_sise", "|".join(cle), SOURCE)
            if dom:
                self.g.ajouter_identifiant(id_, "domaine_cle_site", dom, SOURCE)
            # Inscrits : un nœud propre à la fiche, comme les années ouvertes.
            noeud = f"an:sise:fiche:{id_}"
            ind = INDICATEUR_INSCRITS[sorte]
            effectif = sum(int(x.get("effectif") or 0) for x in lignes)
            self.g.ajouter_noeud(noeud, "diplome_etablissement", f"{self.formations[-1]['intitule']} ({r['etablissement_lib']})",
                                 REGLE, type_formation="sise", attributs={"annee_universitaire": MILLESIME})
            self.g.ajouter_fait({"portee": noeud, "indicateur": ind, "famille": "contexte", "valeur_num": effectif,
                                 "unite": "inscrits", "millesime": MILLESIME, "source_id": SOURCE,
                                 "statistique": "effectif", "methode_code": "sise_effectif_annee",
                                 # Mention de la source, attribuée à SISE, jamais dans l'intitulé (revue du 17/11 : elle s'y
                                 # lisait comme une durée affirmée par nous).
                                 "population": f"inscrits en {MILLESIME}, tous publics" + (
                                     " ; SISE classe ce diplôme en « licence professionnelle en 2 ou 3 ans »"
                                     if sorte == "licence_pro" and en_2_ou_3_ans(lignes) else ""),
                                 "denombre_par_nous": int(len(lignes) > 1), "origine": f"sise:{paysage}:{','.join(codes)}"})
            if self.sabotage == "fiche_avec_capacite":
                self.g.ajouter_fait({"portee": noeud, "indicateur": "capacite_accueil_l2", "famille": "capacite",
                                     "valeur_num": 1, "unite": "places", "millesime": MILLESIME, "source_id": SOURCE,
                                     "statistique": "nombre"})
            self.g.ajouter_lien(id_, noeud, REGLE, version, preuve=f"cle_sise={'|'.join(cle)}")
            self.g.ajouter_lien(id_, su.POSTE_SITE, REGLE, version, nature="rangee_dans", statut="exact_code", ordre=1,
                                preuve="fiche née de SISE (vague 2)")
            self.g.lien[(id_, su.POSTE_SITE, "rangee_dans")]["role"] = "principal"
            self.comptes[f"{sorte}:fiches"] += 1
            if sorte == "licence_pro":
                self._insertion(id_, paysage, codes)

    def _insertion(self, id_: str, paysage: str, codes: list[str]) -> None:
        """Insertion InserSup d'une licence pro neuve (modèle : masters du fil des maths, graphe_fil_maths)."""
        lignes = [x for code in codes for x in self.insersup.get((paysage, code), [])]
        lignes = list({x["id"]: x for x in lignes}.values())
        if not lignes:
            self.comptes["licence_pro:insertion aucune ligne"] += 1
            return
        promo = next((p for p in ORDRE_PROMOS if any(x["promo"] == p for x in lignes)), None)
        candidates = [x for x in lignes if x["promo"] == promo]
        if len(candidates) != 1:
            self.comptes["licence_pro:insertion refusée (plusieurs lignes ou promotion hors liste)"] += 1
            return
        r = candidates[0]
        publiee = CalculInsertion.ligne_insersup(r)
        per = publiee["perimetre"]
        noeud = f"de:insersup:{r['id_paysage_actuel']}:{r['diplome']}"
        attributs = {"dispositif": "InserSup", "regime": "ensemble", "granularite": per["granularite"],
                     "etablissement": per["etablissement"], "diplome": per["diplome"],
                     "perimetre_json": json.dumps(per, ensure_ascii=False, sort_keys=True)}
        self.g.ajouter_noeud(noeud, "diplome_etablissement", f"{r['libelle_diplome']} ({r['uo_lib']})", REGLE_INSERTION,
                             type_formation=r["type_diplome"], attributs=attributs)
        for sys_, val in (("paysage", r["id_paysage"]), ("paysage", r["id_paysage_actuel"]), ("uai", r["etablissement"]),
                          ("sise_diplome", r["diplome"]), ("libelle_officiel_norme", norme_libelle(r["libelle_diplome"]))):
            self.g.ajouter_identifiant(noeud, sys_, val, "insersup")
        ligne = {p["colonne"]: None for p in self.c.proj_insertion}
        ligne.update({"id": id_, **publiee["indicateurs"], "effectif_sortants": publiee["effectif_sortants"],
                      "effectif_poursuivants": publiee["effectif_poursuivants"],
                      "non_diffuse": json.dumps(publiee["non_diffuse"], ensure_ascii=False)})
        communs = {"millesime": r["promo"], "source_id": "insersup", "population": POPULATION,
                   "methode_code": "insersup_appariement", "origine": f"insersup:id={r['id']}",
                   "domaine_portee": f"insersup_sectdis:{r['sectdis_lib']}"}
        effectifs = {h: ("sortants", _entier(r.get(f"nb_sortants_{h}"))) for h in (6, 12, 18)}
        self.c._faits_ligne(noeud, ligne, communs, effectifs)
        self.g.ajouter_lien(id_, noeud, REGLE_INSERTION, self.c.version(REGLE_INSERTION), ordre=1,
                            preuve=communs["origine"])
        self.valeurs.append({"id": id_, "champ": "insertion", "session": "-", "valeur_num": 1, "valeur_texte": "InserSup",
                             "unite": "lignes", "statut": "disponible", "raison": None, "source_id": "insersup",
                             "millesime": f"promotion {r['promo']}", "identifiant_source": f"insersup:id={r['id']}",
                             "rattachement": REGLE_INSERTION, "portee": "formation"})
        self.comptes["licence_pro:insertion rattachée"] += 1

    def meta(self) -> dict:
        return {"regle": REGLE, "nature": NATURE, "millesime": MILLESIME, "sabotage": self.sabotage,
                "comptes": dict(sorted(self.comptes.items()))}


def controler(con: sqlite3.Connection) -> dict[str, list]:
    """T-SISE-FICHE : une fiche de la règle porte sa clé SISE (source SISE) et sa nature ; son nœud d'inscrits ne porte
    que des inscrits."""
    fautes = [(r[0], "fiche née de SISE sans clé SISE") for r in con.execute(
        "SELECT f.id FROM formation f JOIN noeud n ON n.noeud_id = f.id WHERE n.cree_par_regle = ? AND NOT EXISTS ("
        "SELECT 1 FROM identifiant i WHERE i.noeud_id = f.id AND i.systeme = 'cle_sise' AND i.source_id = ?)",
        (REGLE, SOURCE))]
    fautes += [(r[0], r[1]) for r in con.execute(
        "SELECT f.portee, f.indicateur FROM fait f JOIN noeud n ON n.noeud_id = f.portee WHERE n.cree_par_regle = ? "
        "AND f.indicateur NOT IN ('inscrits_lp', 'inscrits_l3', 'inscrits_m2')", (REGLE,))]
    # L'insertion d'une licence pro neuve vient du même code de diplôme SISE que la fiche (règle exacte par construction).
    fautes += [(de, vers, "insertion d'un autre code de diplôme") for de, vers in con.execute(
        "SELECT l.de, l.vers FROM lien l WHERE l.regle_id = ? AND NOT EXISTS (SELECT 1 FROM identifiant a JOIN identifiant b "
        "ON b.noeud_id = l.vers AND b.systeme = 'sise_diplome' AND b.valeur = a.valeur WHERE a.noeud_id = l.de "
        "AND a.systeme = 'sise_diplome')", (REGLE_INSERTION,))]
    out = {"T-SISE-FICHE": fautes[:5]} if fautes else {}
    # T-SISE-LIBELLE (Matteo, relayé par Jarvis le 16/11) : aucun libellé de fiche, de nœud ou de population des deux règles
    # SISE ne dit qu'on peut ENTRER dans l'année. Mesurable par mots ; levier : ORIENTIA_SABOTAGE_FICHES_SISE=libelle_entree.
    # T-SISE-DOUBLON (crainte n°1 de Matteo, 16/11) : aucune L3 née de SISE ; aucune M2 née de SISE dont la mention sert
    # déjà un master de la base dans le même département. Leviers : l3_creee, m2_coaccredite.
    doublons = [(r[0], "L3 née de SISE") for r in con.execute(
        "SELECT f.id FROM formation f JOIN noeud n ON n.noeud_id = f.id WHERE n.cree_par_regle = ? AND f.type = 'licence'",
        (REGLE,))]
    base = {(str(d), forme(i.split(" - ")[0])) for i, d in con.execute(
        "SELECT f.intitule, l.code_departement FROM formation f JOIN lieu l ON l.id = f.id WHERE f.espace = 'mm'")}
    for fid, filiere, d in con.execute(
            "SELECT f.id, f.filiere, l.code_departement FROM formation f JOIN noeud n ON n.noeud_id = f.id "
            "JOIN lieu l ON l.id = f.id WHERE n.cree_par_regle = ? AND f.type = 'master'", (REGLE,)):
        if (str(d), forme(filiere)) in base:
            doublons.append((fid, "M2 née de SISE, master de même mention en base dans le département"))
    lp = {(str(d), forme(seg)) for i, d in con.execute(
        "SELECT f.intitule, l.code_departement FROM formation f JOIN lieu l ON l.id = f.id WHERE f.espace <> 'univ' "
        "AND f.type_libelle = 'Licence professionnelle'") for seg in i.split(" - ")[1:]}
    for fid, filiere, d in con.execute(
            "SELECT f.id, f.filiere, l.code_departement FROM formation f JOIN noeud n ON n.noeud_id = f.id "
            "JOIN lieu l ON l.id = f.id WHERE n.cree_par_regle = ? AND f.type_libelle = 'Licence professionnelle'", (REGLE,)):
        if (str(d), forme(filiere)) in lp:
            doublons.append((fid, "licence pro née de SISE, licence pro de même mention en base dans le département"))
    exclues = exclusions()
    doublons += [(fid, "fiche exclue après relecture") for fid, cle in con.execute(
        "SELECT i.noeud_id, i.valeur FROM identifiant i WHERE i.systeme = 'cle_sise'") if cle in exclues]
    if doublons:
        out["T-SISE-DOUBLON"] = doublons[:5]
    mots = ("entrée", "entree", "admission", "admis ", "accès en", "acces en")
    libelles = [r for r in con.execute(
        "SELECT n.noeud_id, n.libelle FROM noeud n WHERE n.cree_par_regle IN (?, 'sise_annees_ouvertes')", (REGLE,))]
    libelles += [r for r in con.execute(
        "SELECT f.portee, f.population FROM fait f JOIN noeud n ON n.noeud_id = f.portee "
        "WHERE n.cree_par_regle IN (?, 'sise_annees_ouvertes')", (REGLE,))]
    mauvais = [(i, l) for i, l in libelles if any(m in (l or "").lower() for m in mots)]
    if mauvais:
        out["T-SISE-LIBELLE"] = mauvais[:5]
    out.update(controler_lp_a_part(con))
    return out


ANNEE_DE_LICENCE = re.compile(r"\b(L[123]|[123](e|re|ème|ere) année|troisième année|année de licence)\b", re.I)


def intitule_sise(type_lib: str, lib: str, nom_annee: str | None) -> str:
    """Intitulé d'une fiche née de SISE. Le libellé SISE commence parfois par le type (« Master integre franco-allemand
    ... ») : il n'est pas répété (revue d'affichage du 17/11 : « Master Master integre »)."""
    tete = lib if lib.lower().startswith(type_lib.lower() + " ") else f"{type_lib} {lib}"
    return f"{tete}, {nom_annee}" if nom_annee else tete


def en_2_ou_3_ans(lignes: list[dict]) -> bool:
    """SISE classe certaines licences pro en « Licence professionnelle en 2 ou 3 ans » (60 lignes en 2024-25, mesure du
    17/11) : la mention de la source se garde sur la fiche (décision de Jarvis du 17/11) ; elle ne se déduit jamais
    ailleurs (une licence pro compte de 60 à 180 crédits, arrêté du 6/12/2019, art. 2)."""
    return any(x.get("typ_diplome_lib") == "Licence professionnelle en 2 ou 3 ans" for x in lignes)


def controler_lp_a_part(con: sqlite3.Connection) -> dict[str, list]:
    """T-LP-A-PART (Matteo 15610, 17/11) : une licence pro née de SISE est une formation à part entière. Son libellé de
    type est « Licence professionnelle », son intitulé commence par lui, son année de graphe est « LP » (jamais une année
    de licence), et aucun libellé de sa fiche, de son nœud ou de ses chiffres ne nomme une année de licence. Levier :
    ORIENTIA_SABOTAGE_FICHES_SISE=lp_annee_l3."""
    lignes = con.execute(
        "SELECT f.id, f.intitule, f.type_libelle, json_extract(n.attributs_json, '$.annee'), n.libelle FROM formation f "
        "JOIN noeud n ON n.noeud_id = f.id WHERE n.cree_par_regle = ? AND f.type_libelle = 'Licence professionnelle'",
        (REGLE,)).fetchall()
    # Sans licence pro (toutes exclues, ou source sans licence pro), la garantie est sans objet ; elle se falsifie par le
    # levier, et le compte réel se relit sur la base construite (1 088 licences pro le 17/11).
    fautes = []
    for fid, intitule, type_lib, annee, libelle in lignes:
        if annee != "LP":
            fautes.append((fid, f"année de graphe {annee!r}, attendu 'LP'"))
        if not (intitule or "").startswith("Licence professionnelle"):
            fautes.append((fid, f"intitulé {intitule!r}"))
        for texte in (intitule, libelle):
            if ANNEE_DE_LICENCE.search(texte or ""):
                fautes.append((fid, f"libellé qui nomme une année de licence : {texte!r}"))
    fautes += [(portee, f"chiffre {ind!r} : {pop!r}") for portee, ind, pop in con.execute(
        "SELECT f.portee, f.indicateur, f.population FROM fait f JOIN noeud n ON n.noeud_id = f.portee "
        "WHERE n.libelle LIKE 'Licence professionnelle%' AND n.cree_par_regle = ?", (REGLE,))
        if ind != "inscrits_lp" or ANNEE_DE_LICENCE.search(pop or "")]
    return {"T-LP-A-PART": fautes[:5] + ([("...", f"{len(fautes)} fautes")] if len(fautes) > 5 else [])} if fautes else {}
