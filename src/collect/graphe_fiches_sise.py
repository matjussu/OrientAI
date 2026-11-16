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
- licence pro : (Paysage, code de diplôme SISE), toutes les lignes de la clé additionnées ;
- L3 et M2 : (Paysage, type, mention normée) qu'aucune fiche de la base n'ancre (`AnneesOuvertes.servies`).

Leviers de falsification (jamais en usage normal), ORIENTIA_SABOTAGE_FICHES_SISE = fiche_sans_cle (aucune clé SISE),
fiche_avec_capacite (une capacité posée). Chacun doit faire refuser la construction (T-SISE-FICHE).
"""
from __future__ import annotations

import hashlib
import os
import sqlite3
from collections import Counter, defaultdict

from src.collect import sites_universite as su
from src.collect.graphe_annees_ouvertes import MILLESIME, SOURCE
from src.collect.insertion import norme_libelle

REGLE = "sise_fiches_neuves"
NATURE = "sise"
SABOTAGES = ("fiche_sans_cle", "fiche_avec_capacite", "libelle_entree")
INDICATEUR_INSCRITS = {"licence_pro": "inscrits_lp", "L3": "inscrits_l3", "M2": "inscrits_m2"}


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_FICHES_SISE") or None
    if s is not None and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_FICHES_SISE={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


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
                 affichage_sise: dict, inclusion, servies: set) -> None:
        self.c, self.g = constructeur, constructeur.g
        self.formations, self.lieux = formations, lieux
        self.centres, self.affichage_sise, self.inclusion = centres, affichage_sise, inclusion
        self.servies = servies
        # Nom du département par son code, lu sur les lieux déjà en base (le référentiel des communes n'a que le code ;
        # sans lui l'en-tête d'une fiche affichait « Brive-la-Gaillarde (None) », relevé du 16/11).
        self.noms_departement = {l["code_departement"]: l["departement"] for l in lieux
                                 if l.get("code_departement") and l.get("departement")}
        self.sabotage = sabotage()
        self.comptes: Counter = Counter()
        self.groupes: dict[tuple, list[dict]] = defaultdict(list)
        for r in sise:
            t, n = r["typ_diplome_lib"], r["niveau_lib"]
            p = r.get("etablissement_id_paysage")
            if not p:
                continue
            if t.startswith("Licence professionnelle"):
                self.groupes[("licence_pro", p, r["diplom"])].append(r)
            elif t == "Licence LMD" and n == "3ème année":
                k = (p, "licence", norme_libelle(r["libelle_intitule_1"]))
                if k not in self.servies:
                    self.groupes[("L3",) + k].append(r)
            elif t == "Master LMD" and n == "2ème année":
                k = (p, "master", norme_libelle(r["libelle_intitule_1"]))
                if k not in self.servies:
                    self.groupes[("M2",) + k].append(r)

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
            type_, type_lib, annee = {"licence_pro": ("autre", "Licence professionnelle", "L3"),
                                      "L3": ("licence", "Licence", "L3"), "M2": ("master", "Master", "M2")}[sorte]
            # L'intitulé nomme l'année ; il ne dit jamais qu'on peut y entrer (Matteo, relayé par Jarvis le 16/11 : des
            # inscrits prouvent que l'année existe, pas qu'on y entre depuis une autre formation). T-SISE-LIBELLE.
            nom_annee = {"L3": "3e année (L3)", "M2": "2e année (M2)"}.get(sorte)
            dom, regle_dom = self._domaine(lignes)
            self.comptes[f"{sorte}:domaine " + ("calculé" if dom else "non calculé")] += 1
            self.formations.append({
                "id": id_, "espace": "univ", "identifiant_source": f"sise:{'|'.join(cle[1:])}",
                "intitule": f"{type_lib} {lib}" if sorte == "licence_pro" else f"{type_lib} {lib}, {nom_annee}",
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
                                 "population": f"inscrits en {MILLESIME}, tous publics",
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
    out = {"T-SISE-FICHE": fautes[:5]} if fautes else {}
    # T-SISE-LIBELLE (Matteo, relayé par Jarvis le 16/11) : aucun libellé de fiche, de nœud ou de population des deux règles
    # SISE ne dit qu'on peut ENTRER dans l'année. Mesurable par mots ; levier : ORIENTIA_SABOTAGE_FICHES_SISE=libelle_entree.
    mots = ("entrée", "entree", "admission", "admis ", "accès en", "acces en")
    libelles = [r for r in con.execute(
        "SELECT n.noeud_id, n.libelle FROM noeud n WHERE n.cree_par_regle IN (?, 'sise_annees_ouvertes')", (REGLE,))]
    libelles += [r for r in con.execute(
        "SELECT f.portee, f.population FROM fait f JOIN noeud n ON n.noeud_id = f.portee "
        "WHERE n.cree_par_regle IN (?, 'sise_annees_ouvertes')", (REGLE,))]
    mauvais = [(i, l) for i, l in libelles if any(m in (l or "").lower() for m in mots)]
    if mauvais:
        out["T-SISE-LIBELLE"] = mauvais[:5]
    return out
