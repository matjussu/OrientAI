"""Lecture de l'éclaireur de la voie (b) (REGLE.md de ce dossier, section 4), écrite avant le premier appel. 0 USD.

Critères, sur les tours joués par les deux bras :
1. échéances : tours dont la trace porte `echeance`, par bras ;
2. durée : médiane de `latency_s` par bras, et le rapport (b) / A ;
3. paires : chaque valeur écrite par le code depuis un jeton posé (`verification_finale.adosses`, entrées `jeton`),
   avec sa ligne, listée dans `a_relire.md` pour la relecture ; et les discordances de l'appel ;
4. mot changé servi : pour chaque tour de (b) dont l'appel a posé des jetons, le texte à jetons retenu, jetons ramenés à
   un nombre, doit s'apparier exactement au texte v8 reçu (`pose_jetons.texte_v8`) ; un écart = un mot changé servi.
Relevés à part : rejets de l'appel, jetons écartés, appels sautés et leur motif, réécritures, phrases retirées.
Sorties : `lecture.json`, `a_relire.md`.
Usage : .venv/bin/python results/multiversion/2026-10-29_eclaireur_voie_b/lire_eclaireur.py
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
BRAS = {"A": "v2r", "B": "v2rb"}
CHOISIES = ["V-INF-11.0", "V-INF-21.0", "V-SAN-20.0"]      # choisies sur leur sujet, avant lecture (REGLE, section 6)
NOMBRE_V8 = rf"(?:environ\s+)?(?:{pj.CAPTURE})"


def charger(v: str) -> dict:
    f = ICI / f"{v}__vertical.jsonl"
    return {f"{x['id']}.{x['turn']}": x for x in map(json.loads, f.open(encoding="utf-8"))} if f.exists() else {}


def mot_change(t: dict) -> str | None:
    """None si le texte à jetons est le texte v8, chaque jeton à la place d'un seul nombre ; sinon le motif."""
    v8, j = (t.get("texte_v8") or "").strip(), (t.get("texte_jetons") or "").strip()
    if j == v8:
        return None
    # Un jeton discordant est remplacé par le code par `chiffres.FICHE` (`pose_jetons.appliquer`) : c'est un texte du
    # code à la place d'un nombre, pas un mot changé par le modèle (correction du 29/10, vue sur V-INF-11.0).
    j = j.replace(ch.FICHE, "[[psup:0#remplace par le code]]")
    morceaux = ch.VALEUR.split(j)
    # `split` rend les groupes capturés du motif (identifiant, libellé) : on ne garde que le texte entre les jetons.
    litteraux = morceaux[::3]
    motif = NOMBRE_V8.join(re.escape(x) for x in litteraux)
    if len(litteraux) - 1 != len(ch.VALEUR.findall(j)):
        return "découpage inattendu"
    return None if re.fullmatch(motif, v8, re.DOTALL | re.IGNORECASE) else "texte à jetons différent du texte v8"


def main() -> int:
    d = {b: charger(v) for b, v in BRAS.items()}
    cles = sorted(set(d["A"]) & set(d["B"]))
    out = {"tours": cles, "bras": {}, "criteres": {}, "releves": {}}
    for b in BRAS:
        tours = [d[b][k] for k in cles]
        out["bras"][b] = {
            "echeances": [k for k in cles if (d[b][k].get("trace") or {}).get("echeance")],
            "erreurs": [k for k in cles if d[b][k].get("error")],
            "latence_mediane": st.median(t["latency_s"] for t in tours) if tours else None,
            "secours": {k: (d[b][k].get("trace") or {}).get("secours") for k in cles
                        if (d[b][k].get("trace") or {}).get("secours")},
            "reecritures": sum(len((t.get("trace") or {}).get("brouillons") or []) > 1 for t in tours),
            "cout_facture": round(sum(t.get("cout_facture_usd") or 0 for t in tours), 6)}
    a, b = out["bras"]["A"], out["bras"]["B"]
    poses = {k: (d["B"][k].get("trace") or {}).get("pose_jetons") or {} for k in cles}
    ecrites = {k: [x for x in ((d["B"][k].get("trace") or {}).get("verification_finale") or {}).get("adosses", [])
                   if x.get("jeton")] for k in cles}
    mots = {k: mot_change(p) for k, p in poses.items() if p.get("poses")}
    out["criteres"] = {
        "1_echeances": {"A": len(a["echeances"]), "B": len(b["echeances"]),
                        "tenu": len(b["echeances"]) <= len(a["echeances"])},
        "2_duree": {"A": a["latence_mediane"], "B": b["latence_mediane"],
                    "rapport": round(b["latence_mediane"] / a["latence_mediane"], 3) if a["latence_mediane"] else None,
                    "tenu": bool(a["latence_mediane"]) and b["latence_mediane"] <= 1.1 * a["latence_mediane"]},
        "3_paires": {"valeurs_ecrites_depuis_un_jeton": sum(len(v) for v in ecrites.values()),
                     "a_relire": "a_relire.md, section 2", "tenu": "à la relecture"},
        "4_mot_change_servi": {"tours_verifies": len(mots), "ecarts": {k: m for k, m in mots.items() if m},
                               "tenu": not any(mots.values())}}
    out["releves"] = {
        "appels": sum(bool(p.get("appel")) for p in poses.values()),
        "sautes": {k: p.get("motif") for k, p in poses.items() if not p.get("appel")},
        "replis": {k: p.get("erreur") or p.get("motif") for k, p in poses.items() if p.get("repli")},
        "jetons_poses": sum(p.get("poses") or 0 for p in poses.values()),
        "jetons_ecartes": sum(len(p.get("ecartes") or []) for p in poses.values()),
        "discordants": {k: p["discordants"] for k, p in poses.items() if p.get("discordants")},
        "phrases_retirees_apres_pose": {k: p["phrases_retirees"] for k, p in poses.items() if p.get("phrases_retirees")},
        "duree_appel_mediane": st.median([p["secondes"] for p in poses.values() if p.get("secondes")] or [0]),
        "effort_envoye": sorted({str(p.get("effort_envoye")) for p in poses.values() if p.get("appel")})}
    (ICI / "lecture.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    lignes = ["# Éclaireur de la voie (b) : à relire (écrit par `lire_eclaireur.py`)", "",
              "## 1. Trois réponses choisies avant lecture, A et (b) côte à côte", ""]
    for k in CHOISIES:
        if k not in cles:
            lignes += [f"### {k} : non joué par les deux bras", ""]
            continue
        lignes += [f"### {k}", "", f"**Question** : {d['A'][k]['question']}", ""]
        for bb in BRAS:
            lignes += [f"**{bb}** ({d[bb][k]['latency_s']} s) :", "", d[bb][k]["answer"], ""]
    lignes += ["## 2. Valeurs écrites par le code depuis un jeton posé (critère 3), avec leur ligne", ""]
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
    (ICI / "a_relire.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(json.dumps({"criteres": out["criteres"], "releves": {k: v for k, v in out["releves"].items()
                                                               if k in ("appels", "jetons_poses", "jetons_ecartes",
                                                                        "duree_appel_mediane", "effort_envoye")}},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
