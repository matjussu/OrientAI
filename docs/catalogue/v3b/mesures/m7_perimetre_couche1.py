"""Mesure 7 : périmètre exact de la couche 1 (diplômes visés et à grade, écoles de commerce comprises, hors ingénieurs)
et ce qui en sort, pour la conception (ordre 2026-11-16-1340, cadrage de Matteo 15662 à 15686).

Lecture seule, gratuit : bruts Onisep et RNCP du 17/11 (`communs.py`), base SERVIE du train 1 en lecture immuable
(variable V3B_BASE, défaut : `_orientai-ref/train1-2026-11-17-d`, fichier 0cf2d76283bc, vérifié au lancement).

Étapes, chacune comptée :
1. Familles Onisep de départ : « école de commerce » (visé bac+3 et bac+4/5), « école spécialisée, diplôme visé »,
   « école spécialisée, grade de licence », « école spécialisée, grade de master » (`famille_onisep`, carte v0).
2. Sorties, dans l'ordre, une seule raison par action :
   a. établissement public, hors famille « école de commerce », dont le diplôme n'est pas visé (grade seul :
      universités, lycées des CPES, écoles publiques) : hors du lot « écoles privées ». Restent les écoles de commerce
      publiques (EM Strasbourg, IMT-BS : cadrage « écoles de commerce comprises ») et les diplômes visés d'un
      établissement public ;
   b. reconnaissance non confirmée au RNCP : aucun code, ou un type RNCP qui n'est ni visé ni grade (règle 2 du cadrage :
      jamais l'étiquette Onisep seule) ;
   c. fiche RNCP échue au jour de la mesure.
3. Retenues : classe de doublon contre la base servie (même UAI) :
   - D1 : entrée après le bac et UNE fiche Parcoursup du même lieu et du même niveau (Bac + N) ;
   - D2 : entrée après le bac et PLUSIEURS fiches candidates (départage par l'intitulé, à relire) ;
   - N1 : entrée après le bac, lieu en base, aucune fiche du même niveau ;
   - N2 : entrée après le bac, lieu absent de la base ;
   - N3 : entrée en cours d'études (bac+1 à bac+4) : Parcoursup ne recrute pas à ce niveau.
4. Pour les retenues : coût lisible (grammaire `src.collect.couts.lire_cout_onisep`, celle des fiches Parcoursup),
   échéance du RNCP contre un cursus commencé à la rentrée 2027, école certificatrice ou non (SIREN, limite de m2).
5. Échantillon de 20 actions D1 et D2 (graine 20261118), à relire à la main : `RELECTURE-doublons-couche1.md`.

Sortie : m7_perimetre_couche1.json. Un compte nul à une étape porteuse fait échouer le script.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

from communs import annees, bac_plus, empreinte, famille_onisep, for_id, lire_csv, num_rncp

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))
from src.collect.couts import lire_cout_onisep  # noqa: E402

BASE = Path(os.environ.get("V3B_BASE", Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"))
BASE_ATTENDUE = "0cf2d76283bc"          # base du train 1, en prod depuis le 17/11 (docs/prod/empreintes_attendues.json)
AUJOURDHUI = date(2026, 11, 18)
RENTREE_2027 = date(2027, 9, 1)
GRAINE = 20261118
FAMILLES_DEPART = ("école de commerce", "école spécialisée, diplôme visé", "école spécialisée, grade de licence",
                   "école spécialisée, grade de master")
TYPES_RECONNUS = ("Diplôme visé", "Diplôme visé grade de licence", "Diplôme visé grade de master",
                  "Diplôme conférant le grade de Licence", "Diplôme conférant le grade de Master")
# Types de la base qui sont des diplômes nationaux ou d'État : jamais le doublon d'un diplôme d'école visé.
TYPES_NATIONAUX = {"bts", "but", "licence", "las", "pass", "cpge", "cupge", "dn_made", "dna", "ifsi", "efts",
                   "diplome_sante", "deust", "bpjeps", "dejeps", "dsp", "fcil", "titre_pro", "master", "iep",
                   "ecole_ingenieur"}


def siren(siret: str | None) -> str | None:
    s = "".join(ch for ch in (siret or "") if ch.isdigit())
    return s[:9] if len(s) >= 9 else None


def date_fr(texte: str | None) -> date | None:
    try:
        return datetime.strptime((texte or "").strip(), "%d/%m/%Y").date()
    except ValueError:
        return None


def bac_n(texte: str | None) -> int | None:
    m = re.search(r"bac\s*\+\s*(\d)", texte or "", re.I)
    return int(m.group(1)) if m else None


def exige(n: int, quoi: str) -> int:
    if n == 0:
        raise SystemExit(f"compte nul : {quoi} (instrument à vérifier avant toute conclusion)")
    return n


def main() -> None:
    sha = hashlib.sha256(BASE.read_bytes()).hexdigest()[:12]
    if sha != BASE_ATTENDUE and not os.environ.get("V3B_BASE"):
        raise SystemExit(f"base {sha} : attendu {BASE_ATTENDUE} (base du train 1)")
    con = sqlite3.connect(f"file:{BASE}?immutable=1", uri=True)
    par_uai = defaultdict(list)
    for id_, uai, typ, tl, fil, intit, etab in con.execute(
            "SELECT id, uai, type, type_libelle, filiere, intitule, etablissement FROM formation"):
        if uai:
            par_uai[uai.strip()].append({"id": id_, "type": typ, "type_libelle": tl, "filiere": fil,
                                         "intitule": intit, "etablissement": etab})

    actions = lire_csv("actions")
    formations = lire_csv("formations")
    rncp_par_for = {for_id(f["URL et ID Onisep"]): num_rncp(f["code RNCP"]) for f in formations if num_rncp(f["code RNCP"])}
    std = {r["Numero_Fiche"]: r for r in lire_csv("rncp_standard")}
    certif = defaultdict(list)
    for r in lire_csv("rncp_certificateurs"):
        certif[r["Numero_Fiche"]].append((siren(r["Siret_Certificateur"]), r["Nom_Certificateur"]))
    parten = defaultdict(set)
    for r in lire_csv("rncp_partenaires"):
        parten[r["Numero_Fiche"]].add(siren(r["Siret_Partenaire"]))
    siren_uai = {s["code UAI"].strip(): siren(s["n° SIRET"]) for s in lire_csv("structures") if s["code UAI"].strip()}

    depart = [r for r in actions if famille_onisep(r).startswith(FAMILLES_DEPART)]
    exige(len(depart), "familles de départ")
    sorties, retenues = Counter(), []
    sorties_detail = defaultdict(Counter)
    for r in depart:
        fam = famille_onisep(r)
        code = num_rncp(r["FOR URL référentiel"]) or rncp_par_for.get(for_id(r["FOR URL et ID Onisep"]))
        t = (std.get(code, {}).get("Abrege_Intitule") or "").strip() if code else ""
        fin = date_fr(std.get(code, {}).get("Date_Fin_Enregistrement")) if code else None
        if "privé" not in r["ENS statut"] and not t.startswith("Diplôme visé") and fam != "école de commerce":
            raison = "a. établissement public hors écoles de commerce, diplôme sans visa (grade seul ou rien)"
        elif t not in TYPES_RECONNUS:
            raison = ("b. aucun code RNCP" if not code else "b. code RNCP absent de l'export du 17/11" if code not in std
                      else f"b. type RNCP « {t or 'titre sur demande'} »")
        elif fin and fin < AUJOURDHUI:
            raison = "c. fiche RNCP échue"
        else:
            retenues.append((r, code, t, fin))
            continue
        sorties[raison] += 1
        sorties_detail[raison][(fam, r["Lieu d'enseignement (ENS) libellé"][:45])] += 1
    exige(len(retenues), "retenues")

    classes, detail = Counter(), []
    for r, code, t, fin in retenues:
        s, d = bac_plus(r["FOR niveau de sortie"]), annees(r["AF durée cycle standard"])
        entree = s - d if s is not None and d is not None else None
        fiches = par_uai.get(r["ENS code UAI"].strip(), [])
        cand = [f for f in fiches if f["id"].startswith(("psup:", "psup_app:")) and f["type"] not in TYPES_NATIONAUX
                and bac_n(f["filiere"] or f["intitule"]) == s]
        if entree != 0:
            cl = "N3"
        elif not fiches:
            cl = "N2"
        elif not cand:
            cl = "N1"
        else:
            cl = "D1" if len(cand) == 1 else "D2"
        classes[cl] += 1
        lu = lire_cout_onisep(r["AF coût scolarité"])
        fin_cursus = date(RENTREE_2027.year + d, 7, 1) if d else None   # fin supposée : juillet de la dernière année
        sir = siren_uai.get(r["ENS code UAI"].strip())
        sirens_cert = {x for x, _ in certif.get(code, [])}
        detail.append({
            "AF": r["Action de Formation (AF) identifiant Onisep"],
            "classe": cl,
            "famille": famille_onisep(r),
            "statut": r["ENS statut"],
            "intitule_onisep": r["Formation (FOR) libellé"],
            "lieu": r["Lieu d'enseignement (ENS) libellé"],
            "uai": r["ENS code UAI"].strip(),
            "commune": r["ENS commune"],
            "sortie": s, "duree": d, "entree": entree,
            "rncp": code, "rncp_type": t, "rncp_intitule": std[code]["Intitule"],
            "rncp_fin": std[code]["Date_Fin_Enregistrement"],
            "fin_avant_fin_cursus_2027": bool(fin and fin_cursus and fin < fin_cursus),
            "certificateurs": [n for _, n in certif.get(code, [])],
            "ecole_certificatrice": ("inconnu" if not sir else "oui" if sir in sirens_cert
                                     else "partenaire" if sir in parten.get(code, set()) else "non"),
            "cout_texte": " ".join((r["AF coût scolarité"] or "").split()),
            "cout_total": lu.total_eur if lu else None,
            "cout_fourchette": list(lu.fourchette_eur) if lu and lu.fourchette_eur else None,
            "cout_annuel_ecrit": lu.annuel_eur if lu else None,
            "cout_annee": lu.annee if lu else None,
            "candidats": [{k: f[k] for k in ("id", "type", "intitule", "etablissement")} for f in cand],
        })

    n = len(detail)
    cout_total = sum(1 for x in detail if x["cout_total"])
    incoherent = [x["AF"] for x in detail if x["cout_total"] and x["cout_annuel_ecrit"] and x["duree"]
                  and x["cout_annuel_ecrit"] > x["cout_total"]]
    sortie = {
        "entrees": {**{k: empreinte(k) for k in ("actions", "formations", "structures", "rncp_standard",
                                                 "rncp_certificateurs", "rncp_partenaires")}, "base": sha},
        "date_mesure": AUJOURDHUI.isoformat(),
        "depart": {"actions": len(depart), "par_famille": dict(Counter(famille_onisep(r) for r in depart).most_common())},
        "sorties": dict(sorties.most_common()),
        "sorties_exemples": {k: [f"{a} | {b} ({c})" for (a, b), c in v.most_common(6)] for k, v in sorties_detail.items()},
        "retenues": {
            "actions": n,
            "formations_distinctes_RNCP": len({x["rncp"] for x in detail}),
            "lieux_UAI": len({x["uai"] for x in detail}),
            "par_famille": dict(Counter(x["famille"] for x in detail).most_common()),
            "par_type_RNCP": dict(Counter(x["rncp_type"] for x in detail).most_common()),
            "par_entree": dict(Counter(f"bac+{x['entree']}" if x["entree"] else "après le bac" for x in detail).most_common()),
            "classes_doublon": dict(sorted(classes.items())),
            "cout": {
                "total_lisible": f"{cout_total} / {n}",
                "annuel_ecrit": f"{sum(1 for x in detail if x['cout_annuel_ecrit'])} / {n}",
                "fourchette_seule": f"{sum(1 for x in detail if x['cout_fourchette'] and not x['cout_total'])} / {n}",
                "texte_present_ni_total_ni_fourchette": f"{sum(1 for x in detail if x['cout_texte'] and not x['cout_total'] and not x['cout_fourchette'])} / {n}",
                "sans_texte": f"{sum(1 for x in detail if not x['cout_texte'])} / {n}",
                "annuel_superieur_au_total (incohérent)": incoherent,
            },
            "echeance_RNCP_avant_fin_d_un_cursus_commence_en_2027": f"{sum(1 for x in detail if x['fin_avant_fin_cursus_2027'])} / {n}",
            "ecole_certificatrice": dict(Counter(x["ecole_certificatrice"] for x in detail).most_common()),
        },
    }
    exige(classes["D1"] + classes["D2"], "classes D1 et D2")
    rnd = random.Random(GRAINE)
    tirage = rnd.sample([x for x in detail if x["classe"] in ("D1", "D2")], 20)
    sortie["echantillon_doublons"] = [{k: x[k] for k in ("AF", "classe", "intitule_onisep", "lieu", "uai", "sortie", "duree",
                                                        "rncp", "rncp_intitule", "candidats")} for x in tirage]
    (ICI / "m7_perimetre_couche1.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    (ICI / "m7_detail.json").write_text(json.dumps(detail, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in sortie.items() if k != "echantillon_doublons"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
