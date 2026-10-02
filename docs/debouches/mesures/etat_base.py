"""Débouchés : ce que la base C et le dépôt contiennent déjà, par type de formation (ordre 2026-10-02-1745).

    .venv/bin/python docs/debouches/mesures/etat_base.py

Lecture seule, 0 appel modèle, 0 réseau. La base est ouverte en `mode=ro`. Écrit
`docs/debouches/mesures/etat_base.json`, que `docs/debouches/ETAT-BASE-2026-10-02.md` cite clé par clé.

Mesures :
- M0 empreinte : sha256 de la base, comparé au manifeste (on mesure bien la base servie) ;
- M1 par type : fiches, insertion `disponible`, emploi à 12 mois, poursuite d'études, raisons des trous ;
- M2 lignes d'insertion : indicateurs remplis par type, source et promotion ;
- M3 santé : suites d'études portées par la base, par type ;
- M4 masters : origine des admis (MonMaster) et rattachement InserSup possible (exploratoire) ;
- M5 écoles d'ingénieurs : base contre open data Parcoursup 2025, et pourquoi l'écart ;
- M6 bruts non exposés : InserSup, InserJeunes (lycée et CFA), horizons et salaires ;
- M7 pages publiques Parcoursup en cache : sections « Poursuite d'études », « Débouchés professionnels »,
  « La réussite des étudiants » ;
- M8 corpus de l'étape B-2 : listes de métiers ROME (`debouches`) des fiches de la base ;
- M9 corpus v1 de débouchés : lus par quel code (le v2 et la route en lisent-ils un ?) ;
- M10 MonMaster : clés de suites (licences conseillées, débouchés, insertion) dans le cache et l'open data.
"""
from __future__ import annotations

import csv
import glob
import hashlib
import html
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


def con() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norme(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def texte(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def raison_generique(r: str) -> str:
    """Les raisons InserSup portent l'effectif (« 5 sortants ») : regroupées sous une seule forme."""
    r = re.sub(r"\(\d+ sortants?, ", "(N sortants, ", r)
    return re.sub(r"^\d+ diplômes d'ingénieur", "N diplômes d'ingénieur", r)


def m0(c) -> dict:
    manifeste = json.loads((RACINE / "data/processed/base_etape_c.manifest.json").read_text(encoding="utf-8"))
    fichier = sha(BASE)
    attendu = manifeste["sortie"]["sha256_fichier"]
    return {"sha256_fichier": fichier[:12], "manifeste_sha256_fichier": attendu[:12], "egal": fichier == attendu,
            "formations": c.execute("SELECT count(*) FROM formation").fetchone()[0]}


def m1(c) -> dict:
    q_type = """SELECT f.type, count(*) n, sum(v.statut = 'disponible') dispo
                FROM formation f JOIN valeur v ON v.id = f.id AND v.champ = 'insertion' GROUP BY f.type"""
    q_emploi = """SELECT f.type, count(DISTINCT i.id) FROM insertion_ligne i JOIN formation f ON f.id = i.id
                  WHERE coalesce(i.taux_emploi_12m, i.taux_emploi_salarie_fr_12m) IS NOT NULL GROUP BY f.type"""
    q_pours = """SELECT f.type, count(DISTINCT i.id) FROM insertion_ligne i JOIN formation f ON f.id = i.id
                 WHERE i.taux_poursuite_etudes IS NOT NULL OR i.effectif_poursuivants IS NOT NULL GROUP BY f.type"""
    q_raisons = """SELECT f.type, v.raison FROM formation f JOIN valeur v ON v.id = f.id AND v.champ = 'insertion'
                   WHERE v.statut = 'non_disponible'"""
    emploi, pours = dict(c.execute(q_emploi).fetchall()), dict(c.execute(q_pours).fetchall())
    raisons: dict[str, Counter] = defaultdict(Counter)
    for t, r in c.execute(q_raisons):
        raisons[t][raison_generique(r)] += 1
    par_type = {t: {"fiches": n, "insertion_disponible": d, "emploi_12m": emploi.get(t, 0),
                    "poursuite": pours.get(t, 0), "raisons_non_disponible": dict(raisons[t].most_common())}
                for t, n, d in sorted(c.execute(q_type).fetchall(), key=lambda x: -x[1])}
    tot = Counter()
    for t in raisons.values():
        tot.update(t)
    return {"requetes": {"type": q_type, "emploi_12m": q_emploi, "poursuite": q_pours, "raisons": q_raisons},
            "par_type": par_type,
            "total": {"fiches": sum(x["fiches"] for x in par_type.values()),
                      "insertion_disponible": sum(x["insertion_disponible"] for x in par_type.values()),
                      "emploi_12m": sum(emploi.values()), "poursuite": sum(pours.values())},
            "raisons_toutes": dict(tot.most_common())}


INDICATEURS = ("effectif_sortants", "effectif_poursuivants", "taux_emploi_6m", "taux_emploi_12m",
               "taux_poursuite_etudes", "taux_emploi_salarie_fr_6m", "taux_emploi_salarie_fr_12m",
               "taux_emploi_salarie_fr_18m", "taux_emploi_stable_12m", "salaire_median_net_12m_eur")


def m2(c) -> dict:
    q = ("SELECT f.type, i.source_id, i.promotion, i.regime, count(*), count(DISTINCT i.id), "
         + ", ".join(f"sum({x} IS NOT NULL)" for x in INDICATEURS)
         + " FROM insertion_ligne i JOIN formation f ON f.id = i.id GROUP BY 1, 2, 3, 4 ORDER BY 1, 3")
    lignes = [dict(zip(("type", "source_id", "promotion", "regime", "lignes", "formations") + INDICATEURS, r))
              for r in c.execute(q)]
    q_val = ("SELECT source_id, millesime, portee, count(*) FROM valeur WHERE champ = 'insertion' "
             "AND statut = 'disponible' GROUP BY 1, 2, 3")
    return {"requete": q, "lignes": lignes, "requete_valeur": q_val,
            "valeur_insertion": [dict(zip(("source_id", "millesime", "portee", "n"), r)) for r in c.execute(q_val)],
            "non_diffuse": dict(Counter(r[0] for r in c.execute("SELECT non_diffuse FROM insertion_ligne")))}


def m3(c) -> dict:
    q = """SELECT f.type, count(DISTINCT f.id),
             count(DISTINCT CASE WHEN v.champ LIKE 'passage_mmopk%' OR v.champ = 'passage_pass_las_ensemble_national'
                                 THEN f.id END),
             count(DISTINCT CASE WHEN v.champ = 'sante.passage_universite' THEN f.id END),
             count(DISTINCT CASE WHEN v.champ LIKE 'capacites_mmopk%' THEN f.id END),
             count(DISTINCT CASE WHEN v.champ = 'insertion' THEN f.id END)
           FROM formation f LEFT JOIN valeur v ON v.id = f.id AND v.statut = 'disponible'
           WHERE f.domaine = 'sante' GROUP BY f.type ORDER BY 2 DESC"""
    cols = ("fiches", "passage_mmopk_national", "passage_universite", "capacites_universite", "insertion")
    q_lib = ("SELECT type_libelle, count(*) FROM formation WHERE domaine = 'sante' "
             "AND type IN ('diplome_sante', 'autre') GROUP BY 1 ORDER BY 2 DESC")
    q_nd = ("SELECT raison, count(*) FROM valeur WHERE champ = 'sante.passage_universite' "
            "AND statut = 'non_disponible' GROUP BY 1")
    q_nat = ("SELECT champ, valeur_num, millesime, source_id FROM valeur WHERE champ LIKE 'passage%national' "
             "AND statut = 'disponible' GROUP BY champ")
    return {"requete": q, "par_type": {r[0]: dict(zip(cols, r[1:])) for r in c.execute(q)},
            "libelles_paramedical": dict(c.execute(q_lib).fetchall()),
            "passage_universite_raisons": dict(c.execute(q_nd).fetchall()),
            "passage_national": [dict(zip(("champ", "valeur", "millesime", "source_id"), r))
                                 for r in c.execute(q_nat)]}


def m4(c) -> dict:
    q = ("SELECT champ, count(*), sum(statut = 'disponible'), group_concat(DISTINCT millesime) FROM valeur "
         "WHERE champ LIKE 'part_acceptes%' GROUP BY champ")
    origine = {r[0]: {"fiches": r[1], "disponible": r[2], "millesime": r[3]} for r in c.execute(q)}
    # Exploratoire : (Paysage de l'établissement, mention normée) contre les lignes « Master LMD » d'InserSup.
    ids = [r[0] for r in c.execute("SELECT identifiant_source FROM formation WHERE espace = 'mm'")]
    brut = {str(r["ifc"]): r for r in json.loads((RACINE / "data/raw/monmaster_2025.json").read_text(encoding="utf-8"))}
    masters = [brut[i] for i in ids if i in brut]
    idx: dict[tuple, list] = defaultdict(list)
    with (RACINE / "data/raw/insersup_diplomes_ensemble_2023_2024.csv").open(encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["type_diplome_long"] == "Master LMD" and r["diplome"] != "all":
                for p in {r["id_paysage"], r["id_paysage_actuel"]}:
                    idx[(p, norme(r["libelle_diplome"]))].append(r)

    def candidats(m):
        return [r for p in {m["id_paysage"], m["id_paysage_actuel"]} for r in idx.get((p, norme(m["mention"])), [])]

    rattaches = [m for m in masters if candidats(m)]
    avec_taux = [m for m in rattaches
                 if any(r["tx_sortants_en_emploi_sal_fr_12"] not in ("", "nd") for r in candidats(m))]
    return {"requete_origine": q, "origine_admis": origine,
            "insersup_exploratoire": {"masters_base": len(ids), "retrouves_dans_brut_monmaster": len(masters),
                                      "rattachables_paysage_mention": len(rattaches),
                                      "dont_taux_emploi_12m_diffuse": len(avec_taux),
                                      "regle": "(id_paysage ou id_paysage_actuel, mention normée) == (Paysage, "
                                               "libelle_diplome normé) d'une ligne InserSup « Master LMD » ; grain "
                                               "mention x établissement, pas le parcours"}}


def m5(c) -> dict:
    q = "SELECT type_libelle, filiere, count(*) FROM formation WHERE type = 'ecole_ingenieur' GROUP BY 1, 2"
    base = [dict(zip(("type_libelle", "filiere", "n"), r)) for r in c.execute(q)]
    with (RACINE / "data/raw/parcoursup_2025.csv").open(encoding="utf-8-sig") as fh:
        psup = [r for r in csv.DictReader(fh, delimiter=";") if r["fili"] == "Ecole d'Ingénieur"]
    corpus = json.loads((RACINE / "data/processed/formations_etape_b2.json").read_text(encoding="utf-8"))
    ing = [f for f in corpus if f.get("source") == "parcoursup" and f.get("fili_code") == "Ecole d'Ingénieur"]
    dans_base = {r[0] for r in c.execute("SELECT identifiant_source FROM formation WHERE espace = 'psup'")}
    return {"requete_base": q, "base": base, "base_total": sum(x["n"] for x in base),
            "open_data_parcoursup_2025": {"lignes_fili_ecole_ingenieur": len(psup),
                                          "par_filiere": dict(Counter(r["fil_lib_voe_acc"] for r in psup)),
                                          "uai_distincts": len({r["cod_uai"] for r in psup})},
            "corpus_b2": {"fiches": len(ing), "domaine": dict(Counter(f.get("domaine") for f in ing)),
                          "domaine_regle": dict(Counter(f.get("domaine_regle") for f in ing)),
                          "dans_base": sum(1 for f in ing if str(f.get("cod_aff_form")) in dans_base)}}


def m6() -> dict:
    with (RACINE / "data/raw/insersup_diplomes_ensemble_2023_2024.csv").open(encoding="utf-8-sig") as fh:
        ins = list(csv.DictReader(fh, delimiter=";"))

    def rempli(rows, k):
        return sum(1 for r in rows if r[k] not in ("", "nd"))

    with (RACINE / "data/raw/inserjeunes_lycee_pro_bts.csv").open(encoding="utf-8-sig") as fh:
        ij = list(csv.DictReader(fh, delimiter=";"))
    cfa = json.loads((RACINE / "data/processed/inserjeunes_cfa.json").read_text(encoding="utf-8"))
    return {"insersup_brut": {"lignes": len(ins), "par_type_diplome": dict(Counter(r["type_diplome_long"] for r in ins)),
                              "promo": dict(Counter(r["promo"] for r in ins)),
                              "regime_genre_nationalite": dict(Counter(
                                  f"{r['regime_inscription']}|{r['genre']}|{r['nationalite']}" for r in ins)),
                              "rempli": {k: rempli(ins, k) for k in (
                                  "tx_sortants_en_emploi_sal_fr_12", "tx_sortants_en_emploi_sal_fr_24",
                                  "tx_sortants_en_emploi_sal_fr_30", "tx_sortants_en_emploi_stable_12",
                                  "nb_poursuivants_6", "salaire_q2_12", "salaire_q2_30")}},
            "inserjeunes_bts_brut": {"lignes": len(ij), "annee": dict(Counter(r["annee"] for r in ij)),
                                     "rempli": {k: rempli(ij, k) for k in (
                                         "taux_poursuite_etudes", "taux_emploi_6_mois", "taux_emploi_12_mois",
                                         "taux_emploi_18_mois", "taux_emploi_24_mois")}},
            "inserjeunes_cfa_corpus": {"lignes": len(cfa), "cles": sorted({k for r in cfa for k in r}),
                                       "annee": dict(Counter(r.get("annee") for r in cfa))}}


SECTIONS = ("Poursuite d'études", "Débouchés professionnels")


def m7(c) -> dict:
    typ, cle_filiere, etab = {}, {}, {}
    for e, i, t, fi, sp, et in c.execute("SELECT espace, identifiant_source, type, filiere, specialite, etablissement "
                                         "FROM formation WHERE espace IN ('psup', 'psup_app')"):
        typ[i], cle_filiere[i], etab[i] = f"{e}:{t}", (fi, sp), et
    pages = Counter()
    textes: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    reussite: dict[tuple, list] = defaultdict(list)
    # Grain du taux de passage : valeurs par (filière, spécialité) et par établissement, pour chaque type.
    par_filiere: dict[str, dict] = defaultdict(lambda: defaultdict(set))
    par_etab: dict[str, dict] = defaultdict(lambda: defaultdict(set))
    avec_reussite = 0
    non_rattachees = 0
    temoin = Counter()   # témoin du relevé : toute page qui porte le titre doit être trouvée
    for p in sorted(glob.glob(str(RACINE / "data/raw/pages_publiques/psup/*.html"))):
        k = typ.get(os.path.basename(p)[:-5])
        if k is None:
            non_rattachees += 1
            continue
        pages[k] += 1
        s = Path(p).read_text(encoding="utf-8", errors="ignore")
        if "Poursuite d'études" in s:
            temoin["pages_avec_la_chaine"] += 1
        for h in SECTIONS:
            # Titre en <h3> ou en <h4> selon le gabarit de la page (IFSI, PASS, LAS : <h4> ; mesure du 02/10, un
            # premier relevé en <h3> seul rendait 7 IFSI sur 344).
            m = re.search(r"<h([34])[^>]*>\s*" + re.escape(h) + r"\s*</h\1>(.*?)</div>\s*</div>", s, re.S)
            if m and len(texte(m.group(2))) >= 20:
                textes[k][h].append(texte(m.group(2)))
            elif h == "Poursuite d'études" and h in s:
                temoin["ratees" if not m else "texte_trop_court"] += 1
        j = s.find("La réussite des étudiants")
        if j >= 0:
            avec_reussite += 1
            ident = os.path.basename(p)[:-5]
            bloc = s[j:s.find("acc-sources-donnees-reu", j)]
            for lab, val in re.findall(r"fr-text--bold[^>]*>\s*(Taux[^<]*?)\s*</p>\s*<p[^>]*>(.*?)</p>", bloc, re.S):
                reussite[(k, texte(lab))].append(texte(val))
                if texte(lab) == "Taux de passage en 2ème année":
                    par_filiere[k][cle_filiere[ident]].add(texte(val))
                    par_etab[k][etab[ident]].add(texte(val))
    par_type = {k: {"pages": n, **{h: {"avec_texte": len(textes[k][h]), "textes_distincts": len(set(textes[k][h]))}
                                   for h in SECTIONS}} for k, n in pages.most_common()}
    ind = {f"{k} | {lab}": {"pages": len(v), "valeurs_distinctes": len(set(v)),
                            "non_disponible": sum(1 for x in v if "non disponible" in x.lower()),
                            "exemples": sorted(set(v))[:4]} for (k, lab), v in sorted(reussite.items())}
    manifeste = json.loads((RACINE / "data/raw/pages_publiques/manifeste.json").read_text(encoding="utf-8"))
    dates = sorted(v["releve_le"] for k, v in manifeste.items() if k.startswith("psup/"))
    grain = {k: {"cles_filiere_specialite": len(par_filiere[k]),
                 "cles_a_plus_d_une_valeur": sum(1 for v in par_filiere[k].values() if len(v) > 1),
                 "etablissements": len(par_etab[k]),
                 "etablissements_a_plus_d_une_valeur": sum(1 for v in par_etab[k].values() if len(v) > 1)}
             for k in sorted(par_filiere)}
    return {"pages": sum(pages.values()), "non_rattachees": non_rattachees,
            "releve": [dates[0], dates[-1]] if dates else None, "par_type": par_type, "reussite": ind,
            "pages_avec_section_reussite": avec_reussite, "grain_taux_de_passage": grain,
            "temoin_poursuite": {"pages_avec_la_chaine": temoin["pages_avec_la_chaine"], "ratees": temoin["ratees"],
                                 "texte_trop_court": temoin["texte_trop_court"]},
            "total_avec_texte": {h: sum(len(textes[k][h]) for k in textes) for h in SECTIONS}}


def m10() -> dict:
    """MonMaster : le dépôt porte-t-il les licences conseillées, des débouchés ou de l'insertion ?"""
    motif = re.compile(r"(?i)licen|conseil|debouch|insertion|poursuite|metier|emploi|devenir")

    def cles(o, p=""):
        if isinstance(o, dict):
            return [x for k, v in o.items() for x in [p + k, *cles(v, p + k + ".")]]
        return cles(o[0], p + "[].") if isinstance(o, list) and o else []

    cache = sorted({k for f in glob.glob(str(RACINE / "data/raw/pages_publiques/mm/*.json"))
                    for k in cles(json.loads(Path(f).read_text(encoding="utf-8")))})
    brut = sorted({k for r in json.loads((RACINE / "data/raw/monmaster_2025.json").read_text(encoding="utf-8"))
                   for k in r})
    return {"cache_fichiers": len(glob.glob(str(RACINE / "data/raw/pages_publiques/mm/*.json"))),
            "cache_cles": len(cache), "cache_cles_suites": [k for k in cache if motif.search(k)],
            "open_data_cles": len(brut),
            # Hors `n_accept_lp3_total` et consorts (origine des admis, déjà dans la base) : clés de suites.
            "open_data_cles_suites": [k for k in brut if motif.search(k) and not re.search(r"lg3|lp3", k)]}


def m8(c) -> dict:
    typ = dict(c.execute("SELECT identifiant_source, type FROM formation WHERE espace = 'psup'").fetchall())
    corpus = json.loads((RACINE / "data/processed/formations_etape_b2.json").read_text(encoding="utf-8"))
    fs = [f for f in corpus if f.get("source") == "parcoursup" and str(f.get("cod_aff_form")) in typ]
    return {"fiches_psup_base_retrouvees": len(fs), "fiches_psup_base": len(typ),
            "debouches_rome_par_type": dict(Counter(typ[str(f["cod_aff_form"])] for f in fs if f.get("debouches"))),
            "provenance": dict(Counter(str((f.get("provenance") or {}).get("debouches")) for f in fs
                                       if f.get("debouches")))}


CORPUS_V1 = ("insersup_corpus", "inserjeunes_cfa", "inserjeunes_lycee_pro_corpus", "cereq_insertion_stats",
             "parcours_bacheliers_licence", "parcours_bacheliers_corpus", "ip_doc_doctorat", "metiers_corpus",
             "ideo_fiches_metiers", "onisep_metiers", "dares_metiers_2030", "apec_stats_2025", "rncp_certifications")


def m9() -> dict:
    lecteurs: dict[str, list] = {}
    for nom in CORPUS_V1:
        lecteurs[nom] = sorted(str(p.relative_to(RACINE)) for p in (RACINE / "src").rglob("*.py")
                               if nom in p.read_text(encoding="utf-8", errors="ignore"))
    servis = ("src/v2/", "src/base_c/", "src/api/")
    return {"corpus": {n: {"lignes": len(json.loads((RACINE / f"data/processed/{n}.json").read_text(encoding="utf-8"))),
                           "lu_par": l, "lu_par_le_code_servi": [x for x in l if x.startswith(servis)]}
                       for n, l in lecteurs.items()}}


def main() -> None:
    c = con()
    sortie = {"base": m0(c), "M1_par_type": m1(c), "M2_lignes_insertion": m2(c), "M3_sante": m3(c),
              "M4_masters": m4(c), "M5_ecoles_ingenieurs": m5(c), "M6_bruts": m6(), "M7_pages_publiques": m7(c),
              "M8_rome_corpus": m8(c), "M9_corpus_v1": m9(), "M10_monmaster": m10()}
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
