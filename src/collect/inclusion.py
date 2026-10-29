"""Périmètre de la base C piloté par une table : quelles formations entrent, sous quel domaine (ordre 2026-10-27-0900,
lot L0 de la couverture totale, décision de Matteo 13615-13616).

La table `data/reference/domaines/inclusion.csv` remplace six constantes écrites dans le code, que chaque domaine
ajouté devait modifier (relevé du 27/10 sur main 3e751517) : `DOMAINES_DIRECTS`, `REGLES_MATHS`, `REGLES_ECO`,
`EXCLUSIONS`, `SECTEURS_MASTERS` et `MENTIONS_MASTERS_EXCLUES` (`base_etape_c.py`), `DOMAINES_DEMO` (`alternance.py`)
et `CLES_PERIMETRE` / `CLES_VUE_PERIMETRE` (`graphe_fil_maths.py`). Ajouter un domaine = des lignes de cette table
(et, en amont, les règles de la table A `domaines_parcoursup.csv` qui le classent).

Une ligne par critère, `effet` = inclure ou exclure :
- étape `postbac` (fiches Parcoursup, scolaires et en apprentissage) :
  - `domaine` : le domaine de la fiche (posé par la table A à l'étape A) vaut `valeur` ;
  - `regle` : la règle de la table A qui a classé la fiche vaut `valeur`, et son domaine vaut `domaine` ;
  - `regle_filiere_prefixe` (exclure) : `regle|préfixe` de la filière détaillée ;
  - `fili` : la filière très agrégée Parcoursup (BTS...) vaut `valeur` ; `domaine` = « mention » (lot L3 : licences et
    BUT) : clé d'affichage du secteur SISE de la mention (InserSup ; alias relu pour une licence) ; `domaine` =
    « specifique » (lot L4) : clé d'affichage du poste de la ligne de `specifiques_nsf.csv` (src/collect/specifiques.py) ;
    `domaine` = « nsf » : le domaine de la fiche est
    la clé d'affichage de son groupe NSF (`nsf_bts.GroupesBTS`), et une fiche sans groupe ni clé reste dehors, comptée
    (lot L1, ordre 2026-10-27-1200). Les lignes `domaine` et `regle` passent avant (le domaine posé par la table A gagne) ;
  - `tout` : toute fiche, sous son domaine du corpus (construction à blanc seulement, jamais dans la table servie) ;
- étape `master` (MonMaster) :
  - `secteur_sise` : le secteur disciplinaire SISE du parcours vaut `valeur`, rangé sous `domaine` ; `valeur` « * » et
    `domaine` « sise » (lot L2, ordre 2026-10-27-1310) : tout parcours, au domaine de la clé d'affichage de son secteur
    SISE, sinon de sa discipline (`affiche_comme.csv`) ; les lignes de secteur nommé passent avant ;
  - `secteur_mention` : `secteur|mention` ; exclure, ou inclure sous `domaine` (relectures 13645 : MEEF en « Enseignement
    et éducation », AEI en droit), avant toute ligne de secteur ;
  - `tout` : tout parcours, sous `domaine` (construction à blanc seulement).
`affichage` : la clé d'affichage du domaine (`affichage.csv`), que `src/v2/perimetre.json` doit reprendre à l'identique
(test de cohérence) ; `fil_licence_master` : le domaine entre dans le périmètre du fil licence-master
(`graphe_fil_maths`).

Les domaines qui reçoivent des fiches d'apprentissage (étape B) sont ceux des lignes `postbac` incluses : la sélection par
règle se fait ensuite à l'étape C, comme avant la table.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

TABLE = Path(__file__).resolve().parents[2] / "data/reference/domaines/inclusion.csv"
ETAPES = {"postbac": {"domaine", "regle", "regle_filiere_prefixe", "fili", "tout"},
          "master": {"secteur_sise", "secteur_mention", "tout"}}
COLONNES = ("id", "etape", "critere", "valeur", "effet", "domaine", "affichage", "fil_licence_master", "statut",
            "decision", "note")


@dataclass
class Inclusion:
    chemin: Path
    lignes: list[dict]
    domaines_postbac: set[str] = field(default_factory=set)
    regles_postbac: dict[str, str] = field(default_factory=dict)
    exclusions_postbac: list[dict] = field(default_factory=list)
    secteurs_masters: dict[str, str] = field(default_factory=dict)
    mentions_exclues: set[tuple[str, str]] = field(default_factory=set)
    mentions_incluses: dict[tuple[str, str], str] = field(default_factory=dict)
    filis_postbac: dict[str, str] = field(default_factory=dict)
    postbac_tout: bool = False
    master_tout: str | None = None
    master_sise: bool = False

    @classmethod
    def charger(cls, chemin: Path = TABLE) -> "Inclusion":
        with Path(chemin).open(encoding="utf-8") as fh:
            lecteur = csv.DictReader(fh, delimiter=";")
            if tuple(lecteur.fieldnames or ()) != COLONNES:
                raise ValueError(f"{Path(chemin).name} : colonnes {lecteur.fieldnames} au lieu de {list(COLONNES)}")
            lignes = []
            for l in lecteur:
                if None in l or None in l.values():
                    raise ValueError(f"{Path(chemin).name}, ligne {lecteur.line_num} : nombre de champs différent de "
                                     f"{len(COLONNES)} (un « ; » dans une note ?)")
                lignes.append({k: v.strip() for k, v in l.items()})
        ids = [l["id"] for l in lignes]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{Path(chemin).name} : identifiant en double")
        inc = cls(Path(chemin), lignes)
        for l in lignes:
            etape, critere, valeur, effet = l["etape"], l["critere"], l["valeur"], l["effet"]
            if critere not in ETAPES.get(etape, ()):
                raise ValueError(f"{l['id']} : critère {critere!r} inconnu pour l'étape {etape!r}")
            if effet not in ("inclure", "exclure") or (effet == "inclure") != bool(l["domaine"]):
                raise ValueError(f"{l['id']} : une inclusion porte un domaine, une exclusion n'en porte pas")
            if effet == "inclure" and l["fil_licence_master"] not in ("oui", "non"):
                raise ValueError(f"{l['id']} : fil_licence_master vaut oui ou non")
            if etape == "postbac":
                if critere == "domaine":
                    inc.domaines_postbac.add(valeur)
                elif critere == "regle":
                    inc.regles_postbac[valeur] = l["domaine"]
                elif critere == "fili":
                    inc.filis_postbac[valeur] = l["domaine"]
                elif critere == "regle_filiere_prefixe":
                    regle, prefixe = valeur.split("|", 1)
                    inc.exclusions_postbac.append({"regle": regle, "filiere_commence_par": prefixe, "motif": l["note"]})
                else:
                    inc.postbac_tout = True
            else:
                if critere == "secteur_sise" and valeur == "*":
                    if l["domaine"] != "sise":
                        raise ValueError(f"{l['id']} : secteur « * » exige le domaine « sise »")
                    inc.master_sise = True
                elif critere == "secteur_sise":
                    inc.secteurs_masters[valeur] = l["domaine"]
                elif critere == "secteur_mention":
                    secteur, mention = valeur.split("|", 1)
                    if effet == "exclure":
                        inc.mentions_exclues.add((secteur, mention))
                    else:
                        inc.mentions_incluses[(secteur, mention)] = l["domaine"]
                else:
                    inc.master_tout = l["domaine"]
        return inc

    # ── étape C
    def postbac(self, domaine: str | None, regle: str | None, fili: str | None = None) -> bool:
        return self.par_domaine_ou_regle(domaine, regle) or (fili is not None and fili in self.filis_postbac)

    def par_domaine_ou_regle(self, domaine: str | None, regle: str | None) -> bool:
        return (self.postbac_tout or domaine in self.domaines_postbac
                or (regle in self.regles_postbac and self.regles_postbac[regle] == domaine))

    def exclusion(self, regle: str | None, filiere_detaillee: str | None) -> dict | None:
        for e in self.exclusions_postbac:
            if regle == e["regle"] and (filiere_detaillee or "").startswith(e["filiere_commence_par"]):
                return e
        return None

    def domaine_master(self, secteur: str | None, mention: str | None = None) -> str | None:
        """Domaine d'un parcours, ou « sise » (le constructeur le remplace par la clé d'affichage SISE), ou None. Une
        ligne de mention passe avant les lignes de secteur."""
        return (self.mentions_incluses.get((secteur, mention)) or self.secteurs_masters.get(secteur)
                or ("sise" if self.master_sise else self.master_tout))

    def master_exclu(self, secteur: str | None, mention: str | None) -> bool:
        return (secteur, mention) in self.mentions_exclues

    # ── étape B : domaines dont les formations d'apprentissage deviennent des fiches
    def filis_apprentissage(self) -> frozenset[str]:
        """Filières dont toutes les formations d'apprentissage deviennent des fiches, quel que soit leur domaine."""
        return frozenset(self.filis_postbac)

    def domaines_apprentissage(self) -> frozenset[str] | None:
        """None = tous (construction à blanc)."""
        if self.postbac_tout:
            return None
        return frozenset(self.domaines_postbac | set(self.regles_postbac.values()))

    # ── affichage
    def affichage(self) -> dict[str, str]:
        """Domaine d'inclusion -> clé d'affichage, une seule par domaine."""
        out: dict[str, str] = {}
        for l in self.lignes:
            if l["effet"] == "inclure" and l["critere"] not in ("tout", "fili") and l["valeur"] != "*":
                if out.setdefault(l["domaine"], l["affichage"]) != l["affichage"]:
                    raise ValueError(f"{l['id']} : le domaine {l['domaine']!r} a deux clés d'affichage")
        return out

    def cles_fil(self) -> tuple[str, ...]:
        """Clés d'affichage du périmètre du fil licence-master, dans l'ordre de la table. Une ligne « sise » y met toutes
        les clés d'affichage des lignes SISE de `affiche_comme.csv` (lot L2)."""
        cles: list[str] = []
        for l in self.lignes:
            if l["effet"] != "inclure" or l["fil_licence_master"] != "oui":
                continue
            if l["affichage"] in ("nsf", "mention", "specifique"):
                continue                                  # clé par fiche ; les clés SISE viennent de la ligne « sise »
            if l["affichage"] == "sise":
                with (TABLE.parent / "affiche_comme.csv").open(encoding="utf-8") as fh:
                    sise = [r["affichage"] for r in csv.DictReader(fh, delimiter=";") if r["nomenclature"] == "sise"]
                cles += [c for c in dict.fromkeys(sise) if c not in cles]
            elif l["affichage"] not in cles:
                cles.append(l["affichage"])
        return tuple(cles)


def ecarts_avec_src_v2(inclusion: Inclusion, perimetre_inclusion: dict[str, str], types_table: set[str],
                       types_filtrables: set[str], types_exclus: set[str]) -> list[str]:
    """Ce que `src/v2` doit reprendre de la table, et qu'il ne reprend pas (lot L0 : src/v2 reste intact, sa bascule en
    données part avec la version du train P1 ; ce contrôle attrape l'oubli avant toute construction).

    - `perimetre_inclusion` : la table `inclusion` de `src/v2/perimetre.json` (domaine -> clé d'affichage) ;
    - `types_table` : les types que la construction peut poser (table des types et types calculés) ;
    - `types_filtrables` / `types_exclus` : `TypeFormationEco` et `EXCLUS_DU_FILTRE` des outils (avec « master »).
    Une liste vide ne prouve rien si l'un des ensembles est vide : il est refusé.
    """
    # Un domaine posé seulement par des lignes de mention de master (relectures 13645 : MEEF, AEI) est une clé
    # d'affichage, comme les domaines des lignes « sise » : contrôlé avec elles par `domaines_nsf_sans_inclusion`.
    par_mention = {l["domaine"] for l in inclusion.lignes if l["critere"] == "secteur_mention" and l["effet"] == "inclure"}
    autres = {l["domaine"] for l in inclusion.lignes if l["critere"] != "secteur_mention" and l["effet"] == "inclure"}
    table = {d: a for d, a in inclusion.affichage().items() if d not in par_mention - autres}
    if not table or not perimetre_inclusion or not types_table or not types_filtrables:
        raise ValueError("ensemble vide : le contrôle porterait sur zéro élément")
    ecarts = [f"domaine {d!r} : affichage {a!r} dans la table, {perimetre_inclusion.get(d)!r} dans perimetre.json"
              for d, a in sorted(table.items()) if perimetre_inclusion.get(d) != a]
    # Train P1 (B180, ordre 2026-10-27-1915) : une clé d'affichage écrite pour elle-même (`d -> d`) est la raison
    # d'inclusion des fiches entrées par une ligne `fili` (nsf, mention) ou « sise », qui posent la clé par fiche ; elle
    # n'a pas de ligne dans cette table et se contrôle par `domaines_nsf_sans_inclusion`.
    with (TABLE.parent / "affichage.csv").open(encoding="utf-8") as fh:
        cles_affichage = {l["cle"] for l in csv.DictReader(fh, delimiter=";")}
    ecarts += [f"domaine {d!r} : dans perimetre.json, absent de la table" for d in sorted(set(perimetre_inclusion) - set(table))
               if not (perimetre_inclusion[d] == d and d in cles_affichage)]
    ecarts += [f"type {t!r} : posé par la construction, ni filtrable ni exclu nommément dans src/v2/outils.py"
               for t in sorted(types_table - types_filtrables - types_exclus)]
    return ecarts


def affichages_sans_phrase(affichage_csv: Path, phrases: set[str]) -> set[str]:
    """Clés d'affichage validées (`affichage.csv`) sans forme de phrase dans `src/v2/perimetre.json` : le code servi
    refuserait d'ouvrir une base qui les porte (`src/v2/perimetre.py`, `Perimetre.depuis_base`). Liste vide refusée."""
    with Path(affichage_csv).open(encoding="utf-8") as fh:
        valides = {l["cle"] for l in csv.DictReader(fh, delimiter=";") if l["statut"] == "valide"}
    if not valides or not phrases:
        raise ValueError("ensemble vide : le contrôle porterait sur zéro élément")
    return valides - phrases


def domaines_nsf_sans_inclusion(affiche_comme_csv: Path, perimetre_inclusion: dict[str, str]) -> set[str]:
    """Lots L1 et L2 : domaines qu'une ligne `fili` « nsf » ou une ligne de masters « sise » peut poser (toute clé
    d'affichage d'une ligne NSF ou SISE de `affiche_comme.csv`, quel que soit son statut) et que la table `inclusion`
    de `src/v2/perimetre.json` ne connaît pas :
    le code servi refuserait d'ouvrir une base qui en porte (« raison d'inclusion sans domaine d'affichage »)."""
    with Path(affiche_comme_csv).open(encoding="utf-8") as fh:
        cles = {l["affichage"] for l in csv.DictReader(fh, delimiter=";") if l["nomenclature"] in ("nsf", "sise")}
    if not cles or not perimetre_inclusion:
        raise ValueError("ensemble vide : le contrôle porterait sur zéro élément")
    return cles - set(perimetre_inclusion)
