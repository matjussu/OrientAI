"""Mesure 2 : ce que le RNCP ajoute aux familles d'écoles, et la qualité du lien Onisep vers RNCP.

Pour chaque action Onisep qui porte un code RNCP (URL référentiel de l'action, sinon 1b) :
- ce que la fiche RNCP donne : type (Abrege_Intitule), niveau européen, date de fin d'enregistrement, statut actif,
  certificateur(s), codes ROME, voies d'accès (dont l'apprentissage) ;
- l'échéance : fiche échue au 17/11/2026, échéance avant la rentrée 2027 (01/09/2027), avant celle de 2028 ;
- le certificateur est-il l'école ? On compare le SIREN de l'établissement (Onisep 1c, par l'UAI du lieu) aux SIREN des
  certificateurs, puis à ceux des partenaires habilités. Un SIREN absent de 1c rend « non comparable ».
- cohérence du lien, sur TOUTES les actions à code : niveau RNCP compatible avec le niveau de sortie Onisep
  (bac+2 -> 5, bac+3 ou 4 -> 6, bac+5 -> 7, bac+6 et plus -> 7 ou 8) ;
- échantillon tiré avec une graine écrite (GRAINE) pour une relecture à la main : intitulé Onisep contre intitulé
  RNCP, école contre certificateurs. Écrit dans m2_echantillon.json ; verdicts dans ../RELECTURE-echantillon-rncp.md.

Sortie : m2_rncp.json. Lancement : python m2_rncp.py
"""
from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

from communs import FAMILLES, bac_plus, empreinte, for_id, lire_csv, num_rncp

ICI = Path(__file__).resolve().parent
GRAINE = 20261117
TAILLE_ECHANTILLON = 40
AUJOURDHUI = date(2026, 11, 17)
RENTREE_2027 = date(2027, 9, 1)
RENTREE_2028 = date(2028, 9, 1)
NIVEAUX_COMPATIBLES = {1: {"NIV5"}, 2: {"NIV5"}, 3: {"NIV6"}, 4: {"NIV6"}, 5: {"NIV7"}, 6: {"NIV7", "NIV8"},
                       7: {"NIV7", "NIV8"}, 8: {"NIV8"}}


def siren(siret: str | None) -> str | None:
    s = "".join(ch for ch in (siret or "") if ch.isdigit())
    return s[:9] if len(s) >= 9 else None


def date_fr(texte: str | None) -> date | None:
    try:
        return datetime.strptime((texte or "").strip(), "%d/%m/%Y").date()
    except ValueError:
        return None


def taux(n: int, total: int) -> str:
    return f"{n} / {total} ({100 * n / total:.0f} %)" if total else "0 / 0"


def main() -> None:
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
    rome = defaultdict(set)
    for r in lire_csv("rncp_rome"):
        rome[r["Numero_Fiche"]].add(r["Codes_Rome_Code"])
    voies = defaultdict(set)
    for r in lire_csv("rncp_voies"):
        voies[r["Numero_Fiche"]].add(r["Si_Jury"])
    siren_uai = {}
    for s in lire_csv("structures"):
        if s["code UAI"].strip():
            siren_uai[s["code UAI"].strip()] = siren(s["n° SIRET"])

    sortie = {"entrees": {k: empreinte(k) for k in ("actions", "formations", "structures", "rncp_standard",
                                                     "rncp_certificateurs", "rncp_partenaires", "rncp_rome", "rncp_voies")},
              "graine": GRAINE, "familles": {}}
    echantillons = {}
    toutes_voies = Counter()

    for nom, test in FAMILLES.items():
        lignes = [r for r in actions if test(r)]
        avec = []
        for r in lignes:
            code = num_rncp(r["FOR URL référentiel"]) or rncp_par_for.get(for_id(r["FOR URL et ID Onisep"]))
            if code and code in std:
                avec.append((r, code))
        n = len(avec)
        codes = {c for _, c in avec}
        fins = [date_fr(std[c]["Date_Fin_Enregistrement"]) for _, c in avec]
        cmp_cert = Counter()
        for r, c in avec:
            s = siren_uai.get(r["ENS code UAI"].strip())
            sirens_cert = {x for x, _ in certif.get(c, [])}
            if not s:
                cmp_cert["SIREN de l'école inconnu (UAI absent de 1c ou sans SIRET)"] += 1
            elif s in sirens_cert:
                cmp_cert["l'école est certificateur"] += 1
            elif s in parten.get(c, set()):
                cmp_cert["l'école est partenaire habilité, pas certificateur"] += 1
            else:
                cmp_cert["l'école n'apparaît ni comme certificateur ni comme partenaire"] += 1
        niv_ok = Counter()
        for r, c in avec:
            s = bac_plus(r["FOR niveau de sortie"])
            niv = std[c]["Nomenclature_Europe_Niveau"]
            niv_ok["compatible" if s in NIVEAUX_COMPATIBLES and niv in NIVEAUX_COMPATIBLES[s]
                   else f"écart (Onisep bac+{s}, RNCP {niv})"] += 1
        alt = sum(1 for _, c in avec if any("apprentissage" in v.lower() for v in voies.get(c, ())))
        for _, c in avec:
            toutes_voies.update(voies.get(c, ()))
        nb_cert = Counter(len(certif.get(c, [])) for c in codes)
        sortie["familles"][nom] = {
            "actions": len(lignes),
            "actions_avec_code_RNCP_trouve": taux(n, len(lignes)),
            "fiches_RNCP_distinctes": len(codes),
            "type_RNCP (Abrege_Intitule), par action": dict(Counter(std[c]["Abrege_Intitule"] or "(vide : titre sur demande)"
                                                                    for _, c in avec).most_common()),
            "type_d_enregistrement, par action": dict(Counter(std[c]["Type_Enregistrement"] for _, c in avec).most_common()),
            "niveau_europeen, par action": dict(Counter(std[c]["Nomenclature_Europe_Niveau"] for _, c in avec).most_common()),
            "coherence_niveau_Onisep_RNCP": dict(niv_ok.most_common()),
            "fiche_active": taux(sum(1 for _, c in avec if std[c]["Actif"] == "ACTIVE"), n),
            "echeance": {
                "date de fin renseignée": taux(sum(1 for d in fins if d), n),
                "échue au 17/11/2026": taux(sum(1 for d in fins if d and d < AUJOURDHUI), n),
                "échéance avant la rentrée 2027 (01/09/2027)": taux(sum(1 for d in fins if d and AUJOURDHUI <= d < RENTREE_2027), n),
                "échéance entre les rentrées 2027 et 2028": taux(sum(1 for d in fins if d and RENTREE_2027 <= d < RENTREE_2028), n),
                "échéance après le 01/09/2028": taux(sum(1 for d in fins if d and d >= RENTREE_2028), n),
                "par année d'échéance": dict(sorted(Counter(d.year for d in fins if d).items())),
            },
            "certificateur_contre_ecole": dict(cmp_cert.most_common()),
            "nombre_de_certificateurs_par_fiche": dict(sorted(nb_cert.items())),
            "au_moins_un_code_ROME": taux(sum(1 for _, c in avec if rome.get(c)), n),
            "codes_ROME_par_fiche_mediane": sorted(len(rome.get(c, ())) for c in codes)[len(codes) // 2] if codes else None,
            "voie_d_acces_apprentissage_ouverte": taux(alt, n),
        }
        rnd = random.Random(f"{GRAINE}-{nom}")
        tirage = rnd.sample(avec, min(TAILLE_ECHANTILLON, n))
        echantillons[nom] = [{
            "AF": r["Action de Formation (AF) identifiant Onisep"],
            "onisep_intitule": r["Formation (FOR) libellé"],
            "onisep_ecole": r["Lieu d'enseignement (ENS) libellé"],
            "onisep_sortie": r["FOR niveau de sortie"],
            "rncp": c,
            "rncp_intitule": std[c]["Intitule"],
            "rncp_type": std[c]["Abrege_Intitule"],
            "rncp_niveau": std[c]["Nomenclature_Europe_Niveau"],
            "rncp_fin": std[c]["Date_Fin_Enregistrement"],
            "rncp_actif": std[c]["Actif"],
            "certificateurs": [n_ for _, n_ in certif.get(c, [])],
        } for r, c in tirage]

    sortie["voies_d_acces_RNCP_toutes_familles (par action)"] = dict(toutes_voies.most_common())
    (ICI / "m2_rncp.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    (ICI / "m2_echantillon.json").write_text(json.dumps(echantillons, ensure_ascii=False, indent=1))
    print(json.dumps(sortie, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
