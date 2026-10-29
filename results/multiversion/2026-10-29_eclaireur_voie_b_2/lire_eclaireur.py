"""Lecture de l'éclaireur 2 de la voie (b) (REGLE.md de ce dossier, sections 2 et 4, et son avenant), écrite avant le
premier appel. 0 USD.

Critères, sur les tours joués par les deux bras (A = v2s, (b) = v2sb) :
- C1a : sur les tours où la 1re rédaction a fini dans les deux bras (`trace.brouillons` non vide : le brouillon n'est
  ajouté qu'à la fin de la 1re rédaction, `src/v2/pipeline.py`, `_cerveau`), les échéances de (b) ne sont pas plus
  nombreuses que celles de A. Une échéance sur un tour dont la 1re rédaction a fini est survenue après elle.
- C1b : 0 échéance pendant l'appel qui pose les jetons : tour de (b) dont l'échéance est tombée l'appel lancé et sans
  issue tracée, ou dont l'appel s'est replié sur un dépassement de temps (le délai de l'appel est borné par l'échéance).
- C1c : total des échéances de (b) au plus celui de A plus 2.
- C2 : durée médiane du tour de (b) au plus 1,1 fois celle de A.
- C3 : valeurs écrites depuis un jeton, avec leur ligne, dans `a_relire.md` (tenu à la relecture).
- C4 : 0 mot changé servi, lecture étendue au texte du code et au modificateur retiré avec un nombre discordant
  (`docs/chiffres/mesures/rejeu_voie_b/rejouer.py`, `mot_change`, recopiée ci-dessous).
- C5 : 0 « d'(chiffre », « de (chiffre » (B297) ni élision devant une valeur (B298) dans la réponse servie de (b).
- C6 : phrases retirées après la pose, dans `a_relire.md` (tenu à la relecture).
Témoins : `--temoins` fabrique pour chaque critère lu par script un cas qui doit le faire tomber, et rejoue C1a sur
l'éclaireur 1 (règle, section 2 : 13 tours rédigés dans les deux bras, 1 échéance après la rédaction de chaque côté).
Sorties : `lecture.json`, `a_relire.md`.
Usage : .venv/bin/python results/multiversion/2026-10-29_eclaireur_voie_b_2/lire_eclaireur.py [--temoins]
"""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import pose_jetons as pj  # noqa: E402

ICI = Path(__file__).resolve().parent
ECLAIREUR_1 = ICI.parent / "2026-10-29_eclaireur_voie_b"
BRAS = {"A": "v2s", "B": "v2sb"}
# Choisies sur leur sujet, avant toute lecture (REGLE, avenant) : une par domaine, chacune appelant des chiffres.
CHOISIES = ["V-SAN-02.0", "V-INF-08.0", "V-MAT-09.0"]

# C4, lecture étendue, recopiée de `docs/chiffres/mesures/rejeu_voie_b/rejouer.py` (commit 33423edd).
REMPLACE = re.compile(r"(?:[Uu]ne part des \w+ )?" + re.escape(ch.FICHE))
NOMBRE_V8 = (r"(?:(?:(?:un peu )?(?:plus|moins|près) d(?:e\s+|['’]\s*)|presque\s+|environ\s+))?"
             rf"(?:{pj.CAPTURE})")
# C5, mêmes motifs que le rejeu hors ligne.
DEFAUTS = {"B297 modificateur devant le texte du code": re.compile(r"\bd['’]\(chiffre|\bde \(chiffre", re.I),
           "B298 élision devant un nombre": re.compile(r"\b(?:plus|moins|près) d['’](?!(?:1|8|11)\b)\d", re.I)}
DEPASSEMENT = re.compile(r"timeout|time ?out|délai|échéance", re.I)


def charger(dossier: Path, v: str) -> dict:
    f = dossier / f"{v}__vertical.jsonl"
    return {f"{x['id']}.{x['turn']}": x for x in map(json.loads, f.open(encoding="utf-8"))} if f.exists() else {}


def tr(x: dict) -> dict:
    return x.get("trace") or {}


def redige(x: dict) -> bool:
    return bool(tr(x).get("brouillons"))


def mot_change(v8: str, j: str) -> str | None:
    v8, j = (v8 or "").strip(), REMPLACE.sub("[[psup:0#remplace par le code]]", (j or "").strip())
    if j == v8:
        return None
    litteraux = ch.VALEUR.split(j)[::3]
    motif = NOMBRE_V8.join(re.escape(x) for x in litteraux)
    return None if re.fullmatch(motif, v8, re.DOTALL | re.IGNORECASE) else "texte à jetons différent du texte v8"


def echeance_pendant_l_appel(x: dict) -> str | None:
    p = tr(x).get("pose_jetons") or {}
    if not p.get("appel"):
        return None
    if tr(x).get("echeance") and "ok" not in p and not p.get("repli"):
        return "échéance tombée l'appel lancé, sans issue tracée"
    if p.get("repli") and DEPASSEMENT.search(str(p.get("erreur") or "")):
        return f"appel replié sur un dépassement de temps ({str(p.get('erreur'))[:80]})"
    return None


def c1(da: dict, db: dict, cles: list[str]) -> dict:
    rediges = [k for k in cles if redige(da[k]) and redige(db[k])]
    apres = {b: [k for k in rediges if tr(d[k]).get("echeance")] for b, d in (("A", da), ("B", db))}
    total = {b: [k for k in cles if tr(d[k]).get("echeance")] for b, d in (("A", da), ("B", db))}
    pendant = {k: m for k in cles if (m := echeance_pendant_l_appel(db[k]))}
    return {"C1a": {"tours_rediges_deux_bras": len(rediges), "A": apres["A"], "B": apres["B"],
                    "tenu": len(apres["B"]) <= len(apres["A"])},
            "C1b": {"pendant_l_appel": pendant, "tenu": not pendant},
            "C1c": {"A": len(total["A"]), "B": len(total["B"]), "tenu": len(total["B"]) <= len(total["A"]) + 2},
            "totaux_bruts": total}


def c5(db: dict, cles: list[str]) -> dict:
    trouves = {f"{k} | {nom}": m.group(0) for k in cles for nom, rx in DEFAUTS.items()
               for m in [rx.search(db[k].get("answer") or "")] if m}
    return {"occurrences": trouves, "tenu": not trouves}


def c4(db: dict, cles: list[str]) -> dict:
    poses = {k: tr(db[k]).get("pose_jetons") or {} for k in cles}
    mots = {k: mot_change(p.get("texte_v8"), p.get("texte_jetons")) for k, p in poses.items() if p.get("poses")}
    return {"tours_verifies": len(mots), "ecarts": {k: m for k, m in mots.items() if m}, "tenu": not any(mots.values())}


def temoins() -> int:
    """Chaque critère lu par script tombe sur un cas fabriqué ; C1a rend sur l'éclaireur 1 ce que la règle a écrit."""
    ok = {}
    da, db = charger(ECLAIREUR_1, "v2r"), charger(ECLAIREUR_1, "v2rb")
    cles = sorted(set(da) & set(db))
    r = c1(da, db, cles)
    ok["C1a sur l'éclaireur 1 : 13 rédigés, 1 contre 1"] = (r["C1a"]["tours_rediges_deux_bras"] == 13
                                                             and len(r["C1a"]["A"]) == len(r["C1a"]["B"]) == 1)
    ok["C1 sur l'éclaireur 1 : totaux 3 contre 4, C1b tenu"] = (r["C1c"]["A"], r["C1c"]["B"], r["C1b"]["tenu"]) == (3, 4, True)
    rediges = {k: v for k, v in db.items() if redige(v) and not tr(v).get("echeance") and redige(da.get(k, {}))}
    k = next(iter(rediges))
    faux = {**db, k: {**db[k], "trace": {**tr(db[k]), "echeance": {"motif": "fabriqué"}}}}
    ok["C1a tombe : une échéance de plus après la rédaction en (b)"] = (r["C1a"]["tenu"]
                                                                        and not c1(da, faux, cles)["C1a"]["tenu"])
    pose_lancee = {"appel": True, "poses": 0}
    faux = {**db, k: {**db[k], "trace": {**tr(db[k]), "echeance": {"motif": "fabriqué"}, "pose_jetons": pose_lancee}}}
    ok["C1b tombe : échéance l'appel lancé"] = not c1(da, faux, cles)["C1b"]["tenu"]
    faux = {**db, k: {**db[k], "trace": {**tr(db[k]), "pose_jetons": {"appel": True, "repli": True,
                                                                         "erreur": "ReadTimeout: timed out"}}}}
    ok["C1b tombe : appel replié sur un dépassement"] = not c1(da, faux, cles)["C1b"]["tenu"]
    sans = [x for x in cles if not tr(db[x]).get("echeance")][:3]
    faux = {**db, **{x: {**db[x], "trace": {**tr(db[x]), "echeance": {"motif": "fabriqué"}}} for x in sans}}
    ok["C1c tombe : trois échéances de plus en (b)"] = not c1(da, faux, cles)["C1c"]["tenu"]
    for texte in ("Près d'(chiffre à vérifier sur la fiche) des candidats", "plus d'56 % des admis",
                  "moins de (chiffre à vérifier sur la fiche)"):
        ok[f"C5 tombe : « {texte} »"] = not c5({k: {"answer": texte}}, [k])["tenu"]
    ok["C5 laisse passer : « plus d'1 sur 2 »"] = c5({k: {"answer": "plus d'1 sur 2"}}, [k])["tenu"]
    v8 = "Le taux d'accès est de 45 % à Lyon."
    jetons = "Le taux d'accès est de [[psup:1#taux_acces]] à Lyon."
    ok["C4 passe sur un jeton à la place d'un nombre"] = mot_change(v8, jetons) is None
    ok["C4 tombe : un mot ajouté"] = mot_change(v8, jetons.replace("à Lyon", "à Lyon seulement")) is not None
    ok["C4 tombe : un mot retiré"] = mot_change(v8, jetons.replace("d'accès ", "")) is not None
    for nom, vu in ok.items():
        print(f"{'ok ' if vu else 'ROUGE'} {nom}")
    return 0 if all(ok.values()) else 1


def main() -> int:
    d = {b: charger(ICI, v) for b, v in BRAS.items()}
    cles = sorted(set(d["A"]) & set(d["B"]))
    out = {"tours": cles, "bras": {}, "criteres": {}, "releves": {}}
    for b in BRAS:
        tours = [d[b][k] for k in cles]
        out["bras"][b] = {
            "erreurs": [k for k in cles if d[b][k].get("error")],
            "latence_mediane": st.median(t["latency_s"] for t in tours) if tours else None,
            "secours": {k: tr(d[b][k]).get("secours") for k in cles if tr(d[b][k]).get("secours")},
            "reecritures": sum(len(tr(t).get("brouillons") or []) > 1 for t in tours),
            "cout_facture": round(sum(t.get("cout_facture_usd") or 0 for t in tours), 6)}
    a, b = out["bras"]["A"], out["bras"]["B"]
    poses = {k: tr(d["B"][k]).get("pose_jetons") or {} for k in cles}
    ecrites = {k: [x for x in (tr(d["B"][k]).get("verification_finale") or {}).get("adosses", []) if x.get("jeton")]
               for k in cles}
    r1 = c1(d["A"], d["B"], cles)
    out["criteres"] = {
        **{k: r1[k] for k in ("C1a", "C1b", "C1c")},
        "C2_duree": {"A": a["latence_mediane"], "B": b["latence_mediane"],
                     "rapport": round(b["latence_mediane"] / a["latence_mediane"], 3) if a["latence_mediane"] else None,
                     "tenu": bool(a["latence_mediane"]) and b["latence_mediane"] <= 1.1 * a["latence_mediane"]},
        "C3_paires": {"valeurs_ecrites_depuis_un_jeton": sum(len(v) for v in ecrites.values()),
                      "a_relire": "a_relire.md, section 2", "tenu": "à la relecture"},
        "C4_mot_change_servi": c4(d["B"], cles),
        "C5_forme": c5(d["B"], cles),
        "C6_phrases_retirees": {"tours": {k: p["phrases_retirees"] for k, p in poses.items() if p.get("phrases_retirees")},
                                "a_relire": "a_relire.md, section 4", "tenu": "à la relecture"}}
    out["releves"] = {
        "echeances_brutes": {k: v for k, v in r1["totaux_bruts"].items()},
        "C5_forme_dans_A": c5(d["A"], cles)["occurrences"],
        "appels": sum(bool(p.get("appel")) for p in poses.values()),
        "sautes": {k: p.get("motif") for k, p in poses.items() if not p.get("appel")},
        "replis": {k: p.get("erreur") or p.get("motif") for k, p in poses.items() if p.get("repli")},
        "jetons_poses": sum(p.get("poses") or 0 for p in poses.values()),
        "jetons_ecartes": sum(len(p.get("ecartes") or []) for p in poses.values()),
        "discordants": {k: p["discordants"] for k, p in poses.items() if p.get("discordants")},
        "duree_appel_mediane": st.median([p["secondes"] for p in poses.values() if p.get("secondes")] or [0]),
        "effort_envoye": sorted({str(p.get("effort_envoye")) for p in poses.values() if p.get("appel")})}
    (ICI / "lecture.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    lignes = ["# Éclaireur 2 de la voie (b) : à relire (écrit par `lire_eclaireur.py`)", "",
              "## 1. Trois réponses choisies avant lecture, A et (b) côte à côte", ""]
    for k in CHOISIES:
        if k not in cles:
            lignes += [f"### {k} : non joué par les deux bras", ""]
            continue
        lignes += [f"### {k}", "", f"**Question** : {d['A'][k]['question']}", ""]
        for bb in BRAS:
            lignes += [f"**{bb}** ({d[bb][k]['latency_s']} s) :", "", d[bb][k]["answer"], ""]
    lignes += ["## 2. Valeurs écrites par le code depuis un jeton posé (C3), avec leur ligne", ""]
    for k in cles:
        for x in ecrites[k]:
            p = (x.get("porteurs") or [{}])[0]
            lignes.append(f"- {k} | {p.get('id')} | {p.get('cle')} = {x.get('valeur')} | {x.get('ligne', '')[:200]}")
    lignes += ["", "## 3. Discordances de l'appel et jetons écartés", ""]
    for k, p in poses.items():
        for x in p.get("discordants") or []:
            lignes.append(f"- {k} | discordant | {x}")
        for x in p.get("ecartes") or []:
            lignes.append(f"- {k} | écarté | {x}")
    lignes += ["", "## 4. Phrases retirées après la pose (C6)", ""]
    for k, p in poses.items():
        for x in p.get("phrases_retirees") or []:
            lignes.append(f"- {k} | {str(x)[:300]}")
    (ICI / "a_relire.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(json.dumps({"criteres": {k: {kk: vv for kk, vv in v.items() if kk in ("tenu", "A", "B", "rapport",
                                                                              "pendant_l_appel", "ecarts",
                                                                              "occurrences")}
                                   for k, v in out["criteres"].items()}}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(temoins() if "--temoins" in sys.argv else main())
