"""Copie du 29/10 au soir pour l'éclaireur 2 (v2sb, base P2, code corrigé de B302, B303, B305) ; ancien = instrument 51025a386f53
comme dans `rejeu_voie_b/`, nouveau = instrument courant. Le reste est le texte d'origine :
Rejeu hors ligne des tours de (b) de l'éclaireur du 29/10 sur le rendu corrigé (B297, B298, retrait collatéral de
V-MAT-02.1), demande de Jarvis du 29/10. 0 USD, aucun modèle : chaque tour reprend sa propre entrée (`texte_v8`) et la
sortie réelle de l'appel (`sortie_modele`), puis applique l'ancienne chaîne (instrument 51025a386f53, copie figée, retrait
des phrases par jeton) et la nouvelle (`src/v2/pose_jetons.py`, retrait de la phrase relevée), jusqu'au rendu du lot
(`nommer`, `rendre`, `retirer_fragments`), avec les fiches lues en lecture seule dans la base (`fiches.py`).
Sorties : `rejeu.json`, `rejeu.md` (chaque ligne qui change, avant puis après).
Usage : .venv/bin/python docs/chiffres/mesures/rejeu_voie_b/rejouer.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
SOURCE = ICI.parent / "rejeu_voie_b"
RACINE = ICI.parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(SOURCE))
import fiches  # noqa: E402
fiches.BASE = Path("/home/matteo_linux/projets/.orientia-bases-ref/p2_v2s/base_etape_c.sqlite")   # base P2, celle des deux bras
par_id = fiches.par_id
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import pose_jetons as nouveau  # noqa: E402

spec = importlib.util.spec_from_file_location("ancien", SOURCE / "pose_jetons_51025a386f53.py")
ancien = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ancien)
D = RACINE / "results/multiversion/2026-10-29_eclaireur_voie_b_2"
SANS_PUCE = lambda t: re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", t or "").strip()  # noqa: E731
DEFAUTS = {"B297 modificateur devant le texte du code": re.compile(r"\bd['’]\(chiffre|\bde \(chiffre", re.I),
           # On élide devant « un », « huit », « onze » (« plus d'1 sur 2 » est juste) ; « plus d'56 % » est le défaut.
           "B298 élision devant un nombre": re.compile(r"\b(?:plus|moins|près) d['’](?!(?:1|8|11)\b)\d", re.I)}
# Critère 4 (0 mot changé servi), lu sur le rendu corrigé : le texte que le code écrit à la place d'un jeton discordant
# (« Une part des candidats (chiffre à vérifier ...) ») et le modificateur qui part avec lui ne sont pas des mots changés
# par le modèle. Lecture du critère 4 de `lire_eclaireur.py`, étendue à ces deux formes.
REMPLACE = re.compile(r"(?:[Uu]ne part des \w+ )?" + re.escape(ch.FICHE))
NOMBRE_V8 = (r"(?:(?:(?:un peu )?(?:plus|moins|près) d(?:e\s+|['’]\s*)|presque\s+|environ\s+))?"
             rf"(?:{nouveau.CAPTURE})")
# B303 (29/10 au soir) : un nombre discordant seul entre parenthèses part avec elles, FICHE apporte les siennes. Le texte v8
# « (62 %) » face au texte à jetons sans ces parenthèses n'est donc pas un mot changé : les parenthèses sont permises
# autour du nombre, pas un mot.
NOMBRE_V8 = rf"(?:\({NOMBRE_V8}\)|{NOMBRE_V8})"


def mot_change(v8: str, j: str):
    v8, j = (v8 or "").strip(), REMPLACE.sub("[[psup:0#remplace par le code]]", (j or "").strip())
    if j == v8:
        return None
    litteraux = ch.VALEUR.split(j)[::3]
    motif = NOMBRE_V8.join(re.escape(x) for x in litteraux)
    return None if re.fullmatch(motif, v8, re.DOTALL | re.IGNORECASE) else "texte à jetons différent du texte v8"


def chaine(module, v8, sortie, valeurs, ids, pi, par_jeton: bool) -> dict:
    a = module.appliquer(v8, sortie, valeurs, ids)
    texte = a["texte"]
    retirees = []
    if a["paires"] and not a["repli"]:
        c = ch.controler(texte, valeurs, [], ids, pi, [])
        if par_jeton:
            pred = ch.phrases_a_retirer({k: c[k] for k in ("lieux_concurrents", "valeurs_hors_phrase")}, valeurs, [])
        else:
            fautives = {SANS_PUCE(x["phrase"]) for k in ("lieux_concurrents", "valeurs_hors_phrase") for x in c[k]}
            pred = lambda ph: any(f and f in SANS_PUCE(ph) for f in fautives)  # noqa: E731
        texte, retirees = ch.retirer_phrases_marquees(texte, pred)
    jetons_texte = texte
    texte, _ = ch.nommer(texte, valeurs, ids, pi)
    texte, ecrites, invalides = ch.rendre(texte, valeurs, ids, pi, [])
    texte, _ = ch.retirer_fragments(texte)
    return {"rendu": texte, "retirees": retirees, "ecrites": len(ecrites), "invalides": len(invalides),
            "texte_jetons": jetons_texte, "a": a}


cumul: dict[str, list] = {}
out, md = [], ["# Rejeu hors ligne des tours de (b), ancien rendu contre rendu corrigé", ""]
for x in map(json.loads, (D / "v2sb__vertical.jsonl").open(encoding="utf-8")):
    cumul.setdefault(x["id"], []).extend(v for o in x["trace"]["outils"] for v in (o.get("valeurs") or []))
    p = x["trace"].get("pose_jetons") or {}
    if not p.get("texte_v8"):
        continue
    k = f"{x['id']}.{x['turn']}"
    ids = x["trace"].get("ids_rendus_conversation") or []
    pi, valeurs = par_id(ids), cumul[x["id"]]
    o = chaine(ancien, p["texte_v8"], p["sortie_modele"], valeurs, ids, pi, par_jeton=True)
    n = chaine(nouveau, p["texte_v8"], p["sortie_modele"], valeurs, ids, pi, par_jeton=False)
    mot = mot_change(p["texte_v8"], n["a"]["texte"]) if n["a"]["paires"] else None
    temoin = mot_change(p["texte_v8"], n["a"]["texte"].replace(" ", "  ", 1).replace("  ", " a ", 1)) if n["a"]["paires"] else "x"
    r = {"tour": k, "repli": n["a"]["repli"], "jetons": len(n["a"]["paires"]),
         "gardes_v8": sum(bool(q.get("garde_v8")) for q in n["a"]["paires"]),
         "discordants": sum(not q["concorde"] for q in n["a"]["paires"]),
         "valeurs_ecrites": {"avant": o["ecrites"], "apres": n["ecrites"]},
         "phrases_retirees": {"avant": o["retirees"], "apres": n["retirees"]},
         "defauts": {nom: {"avant": len(m.findall(o["rendu"])), "apres": len(m.findall(n["rendu"]))}
                     for nom, m in DEFAUTS.items()},
         "mot_change_servi": mot, "temoin_mot_change_vu": temoin is not None}
    out.append(r)
    avant, apres = o["rendu"].split("\n"), n["rendu"].split("\n")
    changees = [(a, b) for a, b in zip(avant, apres) if a != b] if len(avant) == len(apres) else [("(découpage différent)", "")]
    md += [f"## {k}", "", f"jetons {r['jetons']}, gardés en v8 {r['gardes_v8']}, discordants {r['discordants']}, "
           f"phrases retirées {len(o['retirees'])} -> {len(n['retirees'])}, mot changé servi : {mot or 'aucun'}", ""]
    for a, b in changees:
        md += [f"- avant : {a.strip()}", f"- après : {b.strip()}", ""]
(ICI / "rejeu.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
(ICI / "rejeu.md").write_text("\n".join(md) + "\n", encoding="utf-8")
tot = {nom: {"avant": sum(r["defauts"][nom]["avant"] for r in out), "apres": sum(r["defauts"][nom]["apres"] for r in out)}
       for nom in DEFAUTS}
print(json.dumps({"tours": len(out), "defauts": tot,
                  "phrases_retirees": {"avant": sum(len(r["phrases_retirees"]["avant"]) for r in out),
                                       "apres": sum(len(r["phrases_retirees"]["apres"]) for r in out)},
                  "valeurs_ecrites": {"avant": sum(r["valeurs_ecrites"]["avant"] for r in out),
                                      "apres": sum(r["valeurs_ecrites"]["apres"] for r in out)},
                  "gardes_v8": sum(r["gardes_v8"] for r in out), "discordants": sum(r["discordants"] for r in out),
                  "mot_change_servi": [r["tour"] for r in out if r["mot_change_servi"]],
                  "replis": [r["tour"] for r in out if r["repli"]],
                  "temoin_mot_ajoute_vu_partout": all(r["temoin_mot_change_vu"] for r in out)}, ensure_ascii=False, indent=1))
