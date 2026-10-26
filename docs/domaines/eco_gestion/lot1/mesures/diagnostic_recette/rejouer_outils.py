"""Diagnostic de la recette v2n du 26/10 (ordre 2026-10-26-1430), hors ligne, aucun modèle : rejoue des appels d'outils
EXACTS, relevés dans les traces des bancs, sur un code et une base donnés, et compte les fiches rendues par type.
Activation des outils : celle du test d'accès du lot (`../acces_eco.py`) ; la phrase de périmètre seulement si le code
l'a (v2n). À lancer sous `unshare -rn`.

    python -I rejouer_outils.py <racine_code> <base.sqlite> <appels.json> <sortie.json>

`appels.json` : liste de {"cas", "tour", "outil", "arguments", "profil"} ; `profil` (facultatif) est posé sur l'état de
conversation avant l'appel (même effet que `mettre_a_jour_profil` dans le tour).
"""
import json
import re
import sqlite3
import sys

racine, base, appels, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2 import outils as mod  # noqa: E402
from src.v2.outils import Outils  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

assert mod.__file__.startswith(racine), mod.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
TYPE = dict(con.execute("SELECT id, type FROM formation"))

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
o.activer_lot_v2()
if hasattr(o, "activer_perimetre"):
    o.activer_perimetre()

out = []
for a in json.load(open(appels, encoding="utf-8")):
    etat = EtatConversation()
    if a.get("profil"):
        try:
            o.executer("mettre_a_jour_profil", json.dumps(a["profil"], ensure_ascii=False), etat)
        except Exception as e:  # noqa: BLE001
            print("profil non posé :", e)
    try:
        t, err = o.executer(a["outil"], json.dumps(a["arguments"], ensure_ascii=False), etat).texte, None
    except Exception as e:  # noqa: BLE001 - une exception est une sortie de la sonde
        t, err = "", f"{type(e).__name__}: {e}"
    ids = list(dict.fromkeys(re.findall(r"(?:psup|psup_app|mm):[0-9A-Z]+", t)))
    par_type = {}
    for i in ids:
        par_type[TYPE.get(i, "?")] = par_type.get(TYPE.get(i, "?"), 0) + 1
    out.append({**a, "erreur": err, "fiches": len(ids), "par_type": par_type, "ids": ids[:40],
                "mentions": {k: len(re.findall(p, t, re.I)) for k, p in (
                    ("certificat_de_specialisation", r"Certificat de Sp[ée]cialisation"), ("bac+3", r"bac ?\+ ?3"),
                    ("las", r"\bLAS\b|accès santé"), ("medecine", r"m[ée]decine|MMOPK"),
                    ("droit_non_couvert", r"que par des formations rattachées à un domaine couvert|pas encore couvert|non couvert"))},
                "debut": t[:600], "texte": t})
json.dump({"code": mod.__file__.replace(racine, "<racine>"), "base": base, "appels": out},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    print(f"{x['cas'][:12]:12} {x['tour']:3} {x['outil']:19} fiches={x['fiches']:3} {x['par_type']} {x['mentions']} {x['erreur'] or ''}")
