"""Mesures qui fondent le contrat de données débouchés (ordre 2026-10-02-1845).

    .venv/bin/python docs/debouches/mesures/contrat.py

Lecture seule, 0 appel modèle, 0 réseau ; base ouverte en `mode=ro`. Écrit `docs/debouches/mesures/contrat.json`,
que `docs/debouches/CONTRAT-donnees-debouches.md` cite clé par clé.

- C1 identifiants : UAI, Paysage (open data Parcoursup, cartographie, MonMaster), par espace et par type ;
- C2 ambiguïté de l'UAI : blocs (UAI, type, espace) à plusieurs formations, avant et après la clé de nomenclature
  que porte la fiche ;
- C3 UAI de la fiche contre UAI de la source (InserSup, InserJeunes lycée), par type ;
- C4 nomenclatures : la clé de la fiche retrouvée telle quelle (libellé normé) dans la source, au même établissement ;
- C5 échelle : octets par table (dbstat), par formation et par valeur ; volumes nationaux des open data du dépôt ;
- C6 horizons : indicateurs remplis par horizon, par source et type de diplôme ;
- C7 millésimes présents dans les bruts ;
- C8 BTS rénovés : fiches au nouveau nom, InserJeunes à l'ancien ;
- C9 BTS scolaires par spécialité ;
- C10 portée et rattachement existants (`champ.portee`, `valeur.rattachement`) ;
- C11 doubles licences (intitulé) et statut de leur insertion actuelle ;
- C12 la colonne `formation.domaine` comme axe (couverture, finesse, origine) ;
- C13 écoles d'ingénieurs : sous-type des fiches qui portent une insertion, et diplôme porté.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
SORTIE = Path(__file__).with_suffix(".json")
RAW = RACINE / "data/raw"


def con() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def norme(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"^(specialite|mention|majeure|voie|option)\s+", "", re.sub(r"[^a-z0-9]+", " ", s).strip())
    return re.sub(r"\s+", " ", s).strip()


def lire_csv(nom: str) -> list[dict]:
    with (RAW / nom).open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def cartographie() -> dict[str, dict]:
    par_code = {}
    for r in lire_csv("cartographie_parcoursup_2025.csv"):
        m = re.search(r"g_ta_cod=(\d+)", r.get("fiche") or "")
        if m:
            par_code[m.group(1)] = r
    return par_code


# Clé de nomenclature que la fiche porte, par type (colonne de `formation`). None : aucune clé, la fiche ne porte que
# le nom générique de la filière Parcoursup.
CLE_FICHE = {"bts": "filiere", "but": "filiere", "licence": "specialite", "las": "specialite", "cpge": "filiere",
             "master": "intitule", "pass": "specialite", "ifsi": None, "diplome_sante": "type_libelle",
             "ecole_ingenieur": None, "titre_pro": "type_libelle", "autre": "type_libelle", "cupge": "type_libelle"}


def c1(c, carto) -> dict:
    out = {"uai_rempli": dict((e, [n, k]) for e, n, k in c.execute(
        "SELECT espace, count(*), sum(uai IS NOT NULL AND uai <> '') FROM formation GROUP BY espace"))}
    psup = {r["cod_aff_form"]: r for r in lire_csv("parcoursup_2025.csv")}
    ids = [r[0] for r in c.execute("SELECT identifiant_source FROM formation WHERE espace = 'psup'")]
    out["open_data_parcoursup_paysage_rempli"] = {
        k: sum(1 for i in ids if (psup.get(i) or {}).get(k)) for k in ("etablissement_id_paysage",
                                                                        "composante_id_paysage")}
    out["open_data_parcoursup_fiches"] = len(ids)
    par_type: dict[str, list] = defaultdict(lambda: [0, 0, 0])
    for e, i, t in c.execute("SELECT espace, identifiant_source, type FROM formation WHERE espace IN ('psup', 'psup_app')"):
        k = f"{e}:{t}"
        par_type[k][0] += 1
        if i in carto:
            par_type[k][1] += 1
            if carto[i]["etablissement_id_paysage"]:
                par_type[k][2] += 1
    out["cartographie_par_type"] = {k: dict(zip(("fiches", "dans_cartographie", "paysage_etablissement"), v))
                                    for k, v in sorted(par_type.items(), key=lambda x: -x[1][0])}
    mm = json.loads((RAW / "monmaster_2025.json").read_text(encoding="utf-8"))
    out["monmaster_open_data"] = {"lignes": len(mm), "id_paysage": sum(1 for r in mm if r.get("id_paysage")),
                                  "inm": sum(1 for r in mm if r.get("inm")), "eta_uai": sum(1 for r in mm if r.get("eta_uai"))}
    return out


def c2(c) -> dict:
    out = {}
    for t, col in CLE_FICHE.items():
        rows = c.execute(f"SELECT espace, uai, {col or 'NULL'} FROM formation WHERE type = ?", (t,)).fetchall()
        bloc = Counter((e, u) for e, u, _ in rows)
        apres = Counter((e, u, norme(k)) for e, u, k in rows)
        out[t] = {"fiches": len(rows), "cle_fiche": col,
                  "blocs_uai": len(bloc), "blocs_uai_a_plusieurs": sum(1 for n in bloc.values() if n > 1),
                  "fiches_dans_un_bloc_a_plusieurs": sum(n for n in bloc.values() if n > 1),
                  "blocs_apres_cle": len(apres), "blocs_apres_cle_a_plusieurs": sum(1 for n in apres.values() if n > 1),
                  "fiches_ambigues_apres_cle": sum(n for n in apres.values() if n > 1)}
    return out


def c3_c4(c, carto) -> dict:
    ins = lire_csv("insersup_diplomes_ensemble_2023_2024.csv")
    ij = lire_csv("inserjeunes_lycee_pro_bts.csv")
    uai_ins = {r["etablissement"] for r in ins} | {r["uai_fresq"] for r in ins if r["uai_fresq"]}
    uai_ij = {r["uai"] for r in ij}
    # Libellés de la source, au même établissement.
    lib_ij = defaultdict(set)
    for r in ij:
        if r["annee"] != "cumul 2023-2024":
            continue
        # Deux formes : le libellé entier, et sans « option ... » (règle de `src/collect/insertion.py`, l.124-125,
        # qui a produit les 167 BTS de la base : une fiche sans option couvre toutes les options du lycée).
        lib_ij[r["uai"]].add(norme(r["libelle_formation"]))
        lib_ij[r["uai"]].add(re.sub(r"\s+option\s+.*$", "", norme(r["libelle_formation"])))
    lignes_ij: dict[str, dict[str, set]] = defaultdict(lambda: defaultdict(set))
    for r in ij:
        if r["annee"] == "cumul 2023-2024":
            for cle in {norme(r["libelle_formation"]), re.sub(r"\s+option\s+.*$", "", norme(r["libelle_formation"]))}:
                lignes_ij[r["uai"]][cle].add(r["code_formation_mefstat11"])
    type_ins = {"but": "Bachelor universitaire de technologie", "licence": "Licence générale",
                "ecole_ingenieur": "Diplôme d'ingénieurs", "master": "Master LMD"}
    lib_ins = defaultdict(set)
    for r in ins:
        if r["libelle_diplome"].startswith("Tout"):
            continue   # agrégat « tous les diplômes du type » : pas un diplôme (même filtre que insertion.py, l.107)
        for p in {r["id_paysage"], r["id_paysage_actuel"]} - {""}:
            lib_ins[(p, r["type_diplome_long"])].add(norme(r["libelle_diplome"]))
    mm = {str(r["ifc"]): r for r in json.loads((RAW / "monmaster_2025.json").read_text(encoding="utf-8"))}
    c3 = {}
    c4 = {}
    for t, src in (("bts", "inserjeunes"), ("but", "insersup"), ("licence", "insersup"),
                   ("ecole_ingenieur", "insersup"), ("master", "insersup")):
        rows = c.execute("SELECT espace, identifiant_source, uai, filiere, specialite, intitule FROM formation "
                         "WHERE type = ? AND espace IN ('psup', 'mm')", (t,)).fetchall()
        ens = uai_ij if src == "inserjeunes" else uai_ins
        c3[t] = {"fiches": len(rows), "source": src, "uai_de_la_fiche_dans_la_source": sum(1 for r in rows if r[2] in ens)}
        exact, avec_etab = 0, 0
        # Sens qui compte pour le rattachement : pour UNE fiche, combien de lignes candidates dans la source, au
        # blocage (même établissement, même type) puis après la clé de nomenclature.
        candidats_bloc, candidats_cle = Counter(), Counter()
        for e, i, u, fil, spe, intit in rows:
            if src == "inserjeunes":
                libs = lib_ij.get(u)
                cle = norme(fil)
            else:
                if e == "mm":
                    pays = {mm[i]["id_paysage"], mm[i]["id_paysage_actuel"]} if i in mm else set()
                    cle = norme(mm[i]["mention"]) if i in mm else ""
                else:
                    pays = {(carto.get(i) or {}).get("etablissement_id_paysage")} - {None, ""}
                    # BUT : InserSup publie la spécialité, pas le parcours (insertion.py, `norme_libelle`).
                    cle = norme(spe) if t == "licence" else re.sub(r"\s+parcours\s+.*$", "", norme(fil))
                libs = set().union(*(lib_ins.get((p, type_ins[t]), set()) for p in pays)) if pays else None
            if libs:
                avec_etab += 1
                exact += cle in libs
            candidats_bloc[min(len(libs or ()), 3)] += 1
            if src == "inserjeunes":
                n_cle = len(lignes_ij.get(u, {}).get(cle, ())) if libs else 0
            else:
                n_cle = 1 if libs and cle in libs else 0
            candidats_cle[min(n_cle, 3)] += 1
        c4[t] = {"fiches": len(rows), "etablissement_retrouve_dans_la_source": avec_etab,
                 "cle_fiche_egale_a_un_libelle_de_la_source": exact,
                 "candidats_par_fiche_au_blocage": {("3+" if k == 3 else str(k)): v for k, v in sorted(candidats_bloc.items())},
                 "candidats_par_fiche_apres_cle": {("3+" if k == 3 else str(k)): v for k, v in sorted(candidats_cle.items())},
                 "regle": "libellé normé (accents, casse, ponctuation, préfixe spécialité/mention retirés) de la clé de "
                          "la fiche, égal à un libellé de la source au même établissement (UAI pour InserJeunes, "
                          "Paysage pour InserSup)"}
    return {"C3_uai_fiche_contre_source": c3, "C4_nomenclature": c4}


def c5(c) -> dict:
    octets = dict(c.execute("SELECT name, sum(pgsize) FROM dbstat GROUP BY name").fetchall())
    valeur = sum(v for k, v in octets.items() if k in ("valeur", "sqlite_autoindex_valeur_1", "valeur_champ"))
    commune = sum(v for k, v in octets.items() if k.startswith(("commune", "sqlite_autoindex_commune")))
    n_f = c.execute("SELECT count(*) FROM formation").fetchone()[0]
    n_v = c.execute("SELECT count(*) FROM valeur").fetchone()[0]
    nationaux = {"parcoursup_2025": len(lire_csv("parcoursup_2025.csv")),
                 "parcoursup_apprentissage_2025": len(lire_csv("parcoursup_apprentissage_2025.csv")),
                 "monmaster_2025": len(json.loads((RAW / "monmaster_2025.json").read_text(encoding="utf-8"))),
                 "insersup_brut_lignes": len(lire_csv("insersup_diplomes_ensemble_2023_2024.csv"))}
    import hashlib
    import time
    t0 = time.perf_counter()
    h = hashlib.sha256()
    with BASE.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    sha_s = time.perf_counter() - t0   # machine locale, fichier sans doute en cache : borne basse, pas Railway
    return {"sha256_secondes_local": round(sha_s, 3), "fichier_octets": os.path.getsize(BASE), "octets_par_table": octets, "octets_valeur_et_index": valeur,
            "octets_communes": commune, "formations": n_f, "valeurs": n_v,
            "octets_valeur_par_valeur": round(valeur / n_v, 1), "valeurs_par_formation": round(n_v / n_f, 1),
            "octets_hors_communes_par_formation": round((os.path.getsize(BASE) - commune) / n_f),
            "volumes_nationaux_open_data": nationaux}


def c6() -> dict:
    ins = lire_csv("insersup_diplomes_ensemble_2023_2024.csv")
    par = defaultdict(Counter)
    for r in ins:
        for h in (6, 12, 18, 24, 30):
            if r[f"tx_sortants_en_emploi_sal_fr_{h}"] not in ("", "nd"):
                par[r["type_diplome_long"]][h] += 1
        par[r["type_diplome_long"]]["lignes"] += 1
    ij = lire_csv("inserjeunes_lycee_pro_bts.csv")
    ijh = Counter()
    for r in ij:
        if r["annee"] == "cumul 2023-2024":
            ijh["lignes"] += 1
            for h in (6, 12, 18, 24):
                if r[f"taux_emploi_{h}_mois"]:
                    ijh[h] += 1
    return {"insersup_taux_emploi_salarie_fr_par_horizon": {k: dict(v) for k, v in par.items()},
            "inserjeunes_bts_cumul_2023_2024_par_horizon": dict(ijh)}


def c7() -> dict:
    return {"insersup_promo": dict(Counter(r["promo"] for r in lire_csv("insersup_diplomes_ensemble_2023_2024.csv"))),
            "inserjeunes_bts_annee": dict(Counter(r["annee"] for r in lire_csv("inserjeunes_lycee_pro_bts.csv")))}


def c8(c) -> dict:
    """BTS rénovés : la fiche porte le nouveau nom, InserJeunes (cumul 2023-2024) encore l'ancien. Le couple ancien et
    nouveau nom est écrit ici à la main pour MESURER, pas pour rattacher : la filiation officielle est à lire dans la
    nomenclature des diplômes (BCN), non présente dans le dépôt."""
    couples = {"cybersecurite informatique et reseaux electronique": "systemes numeriques",
               "biologie medicale": "analyses de biologie medicale"}
    ij = Counter(re.sub(r"\s+option\s+.*$", "", norme(r["libelle_formation"]))
                 for r in lire_csv("inserjeunes_lycee_pro_bts.csv") if r["annee"] == "cumul 2023-2024")
    out = {}
    for nouveau, ancien in couples.items():
        fiches = sum(1 for (f,) in c.execute("SELECT filiere FROM formation WHERE type = 'bts' AND espace = 'psup'")
                     if re.sub(r"\s+option\s+.*$", "", norme(f)) == nouveau)
        out[nouveau] = {"fiches_psup": fiches, "lignes_inserjeunes_nouveau_nom": ij.get(nouveau, 0),
                        "ancien_nom_suppose": ancien, "lignes_inserjeunes_ancien_nom": ij.get(ancien, 0)}
    return out


def c12(c) -> dict:
    """La colonne `formation.domaine` comme axe de séparation : couverture, finesse, origine (règle de la table A,
    héritage du corpus historique, cascade de mots-clés, secteur MonMaster)."""
    def famille(r):
        if r is None:
            return "(nul)"
        if r.startswith("MM:"):
            return "MM:secteur_disciplinaire"
        if r in ("anterieur", "cascade"):
            return r
        return "regle_table_A"
    par = defaultdict(Counter)
    for t, d, r in c.execute("SELECT type, domaine, domaine_regle FROM formation"):
        par[t][(d, famille(r))] += 1
    return {"valeurs": dict(c.execute("SELECT domaine, count(*) FROM formation GROUP BY 1").fetchall()),
            "rempli": c.execute("SELECT count(*), sum(domaine IS NOT NULL AND domaine <> '') FROM formation").fetchone(),
            "origine": dict(Counter(famille(r) for (r,) in c.execute("SELECT domaine_regle FROM formation"))),
            "regles_table_A": dict(c.execute(
                "SELECT domaine_regle, count(*) FROM formation WHERE domaine_regle NOT LIKE 'MM:%' "
                "AND domaine_regle NOT IN ('anterieur', 'cascade') GROUP BY 1 ORDER BY 2 DESC").fetchall()),
            "secteurs_monmaster": dict(c.execute(
                "SELECT domaine_regle, count(*) FROM formation WHERE domaine_regle LIKE 'MM:%' GROUP BY 1").fetchall()),
            "par_type": {t: {f"{d} | {o}": n for (d, o), n in v.most_common()} for t, v in sorted(par.items())}}


def main() -> None:
    c = con()
    carto = cartographie()
    sortie = {"C1_identifiants": c1(c, carto), "C2_ambiguite_uai": c2(c), **c3_c4(c, carto), "C5_echelle": c5(c),
              "C6_horizons": c6(), "C7_millesimes": c7(), "C8_bts_renoves": c8(c),
              "C10_portee_existante": {
                  "champ_portee": dict(c.execute("SELECT portee, count(*) FROM champ GROUP BY 1").fetchall()),
                  "valeur_rattachement": dict(c.execute(
                      "SELECT coalesce(rattachement, '(nul)'), count(*) FROM valeur GROUP BY 1 ORDER BY 2 DESC").fetchall())},
              "C11_doubles_licences": dict(c.execute(
                  "SELECT coalesce(v.statut, '(absent)'), count(*) FROM formation f LEFT JOIN valeur v ON v.id = f.id "
                  "AND v.champ = 'insertion' WHERE f.type = 'licence' AND (lower(f.intitule) LIKE '%double%' "
                  "OR lower(f.intitule) LIKE '%bi-licence%' OR lower(f.intitule) LIKE '%bidisciplinaire%') "
                  "GROUP BY 1").fetchall()),
              "C12_axe_domaine": c12(c),
              # Écoles d'ingénieurs avec insertion disponible, par libellé de type : un bachelor (bac+3) qui porte
              # l'insertion d'un diplôme d'ingénieur traverse les niveaux.
              "C13_ecoles_insertion_par_sous_type": dict(c.execute(
                  "SELECT f.type_libelle, count(*) FROM formation f JOIN valeur v ON v.id = f.id "
                  "AND v.champ = 'insertion' AND v.statut = 'disponible' WHERE f.type = 'ecole_ingenieur' "
                  "GROUP BY 1").fetchall()),
              "C13_diplomes_portes_par_les_bachelors": dict(c.execute(
                  "SELECT i.diplome LIKE 'INGENIEUR%', count(DISTINCT f.id) FROM formation f JOIN insertion_ligne i "
                  "ON i.id = f.id WHERE f.type = 'ecole_ingenieur' AND f.type_libelle LIKE 'Bachelor%' "
                  "GROUP BY 1").fetchall()),
              "C9_bts_par_specialite": dict(c.execute(
                  "SELECT filiere, count(*) FROM formation WHERE type = 'bts' AND espace = 'psup' GROUP BY filiere "
                  "ORDER BY 2 DESC").fetchall())}
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
