"""V3b couche 1, commit C1 : données GELÉES dans `data/reference/`, que la construction de la base (C2) lira seules,
sans les bruts hors dépôt (PLAN-construction-couche1.md, section 1 ; arbitrage de Jarvis du 18/11 : aucun code moteur
ni de construction dans ce commit).

Écrit :
- `v3b_actions.json` : les 342 lignes retenues (338 actions Onisep, 4 à deux lieux ; B524), une par action et par lieu,
  avec ce que disent les sources, déjà lu : porte d'entrée, type RNCP et date de fin, intitulés, sigle Onisep, prix ;
- `v3b_insersup.json` : pour chaque ligne InserSup retenue par `v3b_rattachements.csv`, les trois parts à 12 mois
  (emploi salarié en France, poursuite d'études, autre situation), l'effectif, la promotion, le salaire médian et sa
  promotion (calcul de `../mesures/m8_insersup_lisibilite.py`) ;
- `v3b_places_ecoles.csv` : pour chaque ligne de places liée, l'école de la ligne (motif du lieu Onisep et de la
  commune, table relue de `proposer_places.py`) : le contrôle T-V3B-PLACES vérifie que la fiche est de cette école.
Chaque fichier porte l'empreinte de ses entrées. Prix (T-V3B-PRIX, D7) : moyenne par an = total de la source / durée,
arrondie à la centaine sous 10 000 euros et au millier au-dessus ; une fourchette n'a pas de moyenne ; un total plus
petit qu'un « par an » écrit est écarté ; un « par an » partiel n'est jamais pris pour annuel (il n'est pas gelé).
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(ICI.parent / "mesures"))
sys.path.insert(0, str(ICI))
from communs import BRUTS, fiches_xml, for_id, lire_csv  # noqa: E402
from m8_insersup_lisibilite import nombre, part  # noqa: E402

REF = DEPOT / "data/reference"
M7 = ICI.parent / "mesures/m7_detail.json"
INSERSUP = BRUTS / "insersup_vises_2026-11-18.json"
PORTE = {0: "L1", 1: "L2", 2: "L3", 3: "M1", 4: "M2"}
DERNIERE_BASE_NON_SALARIES = "2022"   # description du jeu InserSup : la base des non-salariés s'arrête à 2023 (m8)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def arrondi_d7(x: float) -> int:
    """D7 : au millier au-dessus de 10 000 euros, à la centaine en dessous (demi vers le haut, jamais au pair)."""
    pas = 1000 if x >= 10_000 else 100
    return int(x / pas + 0.5) * pas


def prix(a: dict) -> dict:
    total, fourchette, annuel, duree = a["cout_total"], a["cout_fourchette"], a["cout_annuel_ecrit"], a["duree"]
    base = {"texte_source": a["cout_texte"], "annee_tarif": a["cout_annee"]}
    if fourchette:
        return {**base, "statut": "fourchette", "min": fourchette[0], "max": fourchette[1]}
    if total and annuel and annuel > total:
        return {**base, "statut": "ecarte", "raison": "un « par an » écrit dépasse le total"}
    # Revue des 20 fiches (Jarvis, 18/11) : « 4 500 euros la 1re année, gratuit en apprentissage la 2e et 3e années »
    # donnait 4 500 pour 3 ans, soit « environ 1 500 euros par an ». Quand le total écrit égale le prix de la seule 1re
    # année d'un cursus de plus d'un an, la fiche dit ce prix et la phrase de l'Onisep pour la suite, sans moyenne.
    # Mesure du 18/11 sur les 342 lignes : 3 cas (ESTA Belfort, AF.35526, AF.125152).
    m = re.search(r"(\d[\d ]*) euros (?:la|en) 1re année", a["cout_texte"] or "")
    if total and duree and duree > 1 and m and int(m.group(1).replace(" ", "")) == total:
        suite = re.sub(r"^.*?1re année\s*[,;.]?\s*", "", re.search(r"\((.*)\)", a["cout_texte"]).group(1)).strip(" .")
        return {**base, "statut": "premiere_annee", "premiere_annee": total, "duree": duree, "suite": suite}
    if total and duree:
        return {**base, "statut": "total", "total": total, "duree": duree, "moyen_an_brut": round(total / duree, 1),
                "moyen_an": arrondi_d7(total / duree),
                "par_an_partiel_ignore": bool(annuel and annuel * duree != total)}
    return {**base, "statut": "non_publie"}


def main() -> None:
    m7 = json.loads(M7.read_text(encoding="utf-8"))
    # Index par (action, UAI) : 4 actions sont listées à deux lieux (B524 ; défaut vu par la relecture indépendante).
    actions = {(r["Action de Formation (AF) identifiant Onisep"], r["ENS code UAI"].strip()): r for r in lire_csv("actions")}
    xml = fiches_xml()
    # Noms de recherche (retour de Matteo 15742, décision de Jarvis du 18/11) : sigle de l'établissement (structures
    # Onisep, colonne « sigle »), sous-domaines du « FOR indexation domaine web Onisep » de l'action, métiers liés de la
    # fiche formation Onisep (nom, formes masculine et féminine, synonymes). Mesure du 18/11 : 94 lignes sur 342 ont un
    # sigle, 165 ont des métiers liés. Aucun mot tapé.
    sigles = {r["code UAI"].strip(): r["sigle"].strip() for r in lire_csv("structures") if r["code UAI"].strip()}

    def domaines(texte: str) -> list[str]:
        return sorted({d.split("/")[-1].strip() for d in (texte or "").split("|") if d.strip()})

    def metiers(fx) -> list[str]:
        mf = fx.find("metiers_formation") if fx is not None else None
        noms = set()
        for m in (mf if mf is not None else []):
            for tag in ("nom_metier", "libelle_masculin", "libelle_feminin"):
                if (m.findtext(tag) or "").strip():
                    noms.add(m.findtext(tag).strip())
            for syn in m.iter("synonyme"):
                if (syn.text or "").strip():
                    noms.add(syn.text.strip())
        return sorted(noms)
    with open(REF / "v3b_rattachements.csv", encoding="utf-8") as f:
        rat = {r["cle"]: r for r in csv.DictReader(f, delimiter=";")}
    sortie = []
    for a in m7:
        cle = f"{a['AF']}|{a['uai']}"
        brut = actions[(a["AF"], a["uai"])]
        fx = xml.get(for_id(brut["FOR URL et ID Onisep"]))
        sortie.append({"cle": cle, "AF": a["AF"], "uai": a["uai"], "lieu": a["lieu"], "commune": a["commune"],
                       "statut_lieu": a["statut"], "famille_onisep": a["famille"], "classe": a["classe"],
                       "intitule_onisep": a["intitule_onisep"],
                       "sigle_onisep": (fx.findtext("sigle") or "").strip() if fx is not None else "",
                       "sigle_etablissement": sigles.get(a["uai"], ""),
                       "domaines_onisep": domaines(brut["FOR indexation domaine web Onisep"]),
                       "metiers_onisep": metiers(fx),
                       "sortie_bac_plus": a["sortie"], "duree_ans": a["duree"], "entree_bac_plus": a["entree"],
                       "porte": PORTE.get(a["entree"]), "rncp": a["rncp"], "rncp_type": a["rncp_type"],
                       "rncp_intitule": a["rncp_intitule"], "rncp_fin": a["rncp_fin"],
                       "certificateurs": a["certificateurs"], "prix": prix(a),
                       "geo": {"adresse": brut["ENS adresse"], "code_postal": brut["ENS code postal"],
                               "departement": brut["ENS département"], "academie": brut["ENS académie"],
                               "region": brut["ENS région"], "lat": float(brut["ENS latitude"]) if brut["ENS latitude"] else None,
                               "lon": float(brut["ENS longitude"]) if brut["ENS longitude"] else None},
                       "page_onisep_formation": brut["FOR URL et ID Onisep"], "page_action": brut["AF page web"],
                       "rattachement": rat[cle]["statut"] if cle in rat else "entree_en_cours_d_etudes"})
    if len(sortie) != 342 or len({x["AF"] for x in sortie}) != 338:
        raise SystemExit(f"périmètre inattendu : {len(sortie)} lignes, {len({x['AF'] for x in sortie})} actions")
    (REF / "v3b_actions.json").write_text(json.dumps(
        {"entrees": {"m7_detail": sha(M7), "onisep_actions": sha(BRUTS / "ideo_es_2026-10-20.csv"),
                     "onisep_fiches_xml": sha(BRUTS / "ideo_fiches_formations.xml"),
                     "rncp_export": sha(BRUTS / "rncp_export_csv_2026-11-17.zip"),
                     "v3b_rattachements": sha(REF / "v3b_rattachements.csv")},
         "lignes": sortie}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ── InserSup : une entrée par couple retenu ──
    brut = json.loads(INSERSUP.read_bytes())
    voulus = {(r["insersup_uai"], r["insersup_diplome"]) for r in rat.values() if r["insersup_uai"]}
    # Entrées en cours d'études (table relue des 144, demande de Jarvis du 18/11).
    with open(REF / "v3b_insersup_n3.csv", encoding="utf-8") as f:
        voulus |= {(r["insersup_uai"], r["insersup_diplome"]) for r in csv.DictReader(f, delimiter=";")
                   if r["insersup_uai"]}
    ins = {}
    for (u, d) in sorted(voulus):
        lignes = [r for r in brut if r["etablissement"] == u and r["diplome"] == d]
        if not lignes:
            raise SystemExit(f"couple InserSup introuvable : {u} {d}")
        avec = [r for r in lignes if nombre(r.get("nb_sortants_12")) is not None]
        e = {"uai": u, "diplome": d, "libelle": lignes[0]["libelle_diplome"], "uo_lib": lignes[0]["uo_lib"]}
        if avec:
            r = max(avec, key=lambda x: max(x["promo"]))
            s, p = nombre(r["nb_sortants_12"]), nombre(r.get("nb_poursuivants_12"))
            tx = nombre(r.get("tx_sortants_en_emploi_sal_fr_12"))
            e["promo"] = r["promo"]
            if tx is None or p is None:
                e["statut"] = "non_publie"
                e["raison"] = "taux non publié (effectif sous 20, même cumulé)" if tx is None else "poursuivants non publiés"
            else:
                emp = nombre(r.get("nb_sortants_en_emploi_sal_fr_12")) or tx * s / 100
                dip = s + p
                e.update({"statut": "publie", "diplomes": int(dip), "part_emploi_sal_fr": part(emp, dip),
                          "part_poursuite": part(p, dip), "part_autre": part(dip - emp - p, dip),
                          "taux_brut_sortants": tx,
                          "taux_non_salarie": (nombre(r.get("tx_sortants_en_emploi_non_sal_12"))
                                               if max(r["promo"]) <= DERNIERE_BASE_NON_SALARIES else None)})
        else:
            e["statut"] = "non_publie"
            e["raison"] = "aucune promotion avec des sortants à 12 mois"
        sal = [(max(r["promo"]), nombre(r["salaire_q2_12"])) for r in lignes if nombre(r.get("salaire_q2_12")) is not None]
        if sal:
            promo, val = max(sal)
            e["salaire_median_12"] = {"valeur": val, "promo": promo}
        ins[f"{u}|{d}"] = e
    (REF / "v3b_insersup.json").write_text(json.dumps(
        {"entrees": {"insersup": sha(INSERSUP), "v3b_rattachements": sha(REF / "v3b_rattachements.csv"),
                     "v3b_insersup_n3": sha(REF / "v3b_insersup_n3.csv")},
         "dernier_millesime_non_salaries": DERNIERE_BASE_NON_SALARIES, "couples": ins},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ── École de chaque ligne de places liée ──
    from proposer_places import ECOLES
    with open(REF / "v3b_places_2026.csv", encoding="utf-8") as f:
        pl = list(csv.DictReader(f, delimiter=";"))
    vus, ecoles = set(), []
    for r in pl:
        if r["statut"] != "lie" or r["n"] in vus:
            continue
        vus.add(r["n"])
        regle = [e for e in ECOLES if re.match(e[0], r["ecole_programme"])]
        if len(regle) != 1:
            raise SystemExit(f"ligne de places {r['n']} : école non unique")
        ecoles.append({"n": r["n"], "rncp": r["rncp"], "ecole_programme": r["ecole_programme"],
                       "motif_lieu": regle[0][1], "motif_commune": regle[0][2] or ""})
    with open(REF / "v3b_places_ecoles.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ecoles[0]), delimiter=";")
        w.writeheader()
        w.writerows(ecoles)
    from collections import Counter
    print(json.dumps({"actions": len(sortie), "prix": dict(Counter(x["prix"]["statut"] for x in sortie)),
                      "portes": dict(Counter(x["porte"] for x in sortie)),
                      "insersup": dict(Counter(e["statut"] for e in ins.values())),
                      "insersup_salaire": sum(1 for e in ins.values() if "salaire_median_12" in e),
                      "places_lignes_liees": len(ecoles)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
