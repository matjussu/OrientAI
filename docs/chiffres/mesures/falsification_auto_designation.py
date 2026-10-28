"""B285, option (c) : auto-désignation d'un chiffre libre. Test de falsification avant toute conception. 0 USD.

Règle testée : un chiffre libre (%, €, places) est réécrit par le code comme la valeur de la formation que sa
proposition désigne, et elle seule, s'il égale une valeur de même unité de cette formation, à la tolérance du
vérificateur. Paire fausse fabriquée (règle écrite avant le run) : dans le dernier brouillon des versions v2l à v2r,
pour chaque chiffre à paire juste (formation A désignée dans sa proposition, `etat_des_lieux.paires`), le marqueur [[A]]
de la proposition est remplacé par celui d'une autre formation B désignée dans la même réponse. La règle accepte à tort
si le chiffre égale aussi une valeur de B (coïncidence). Mesuré : part des paires fausses ainsi acceptées, et la même
part en exigeant aussi la même notion que celle de la valeur de A (clé sans l'année).
Usage : .venv/bin/python docs/chiffres/mesures/falsification_auto_designation.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
from falsification_paires import tours  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402


def main() -> int:
    n = Counter()
    for x, b, valeurs in tours():
        designes = list(dict.fromkeys(MARQUEUR.findall(b)))
        eleve = vf.chiffres_eleve(edl.messages_eleve(x))
        for p in edl.paires(b, valeurs, eleve):
            if p["statut"] != "juste" or p["unite"] not in ("pct", "eur", "places"):
                continue
            tol = vf.TOLERANCE[p["unite"]]
            a = next((i for i in p["candidats"] if any(v["id"] == i and v["unite"] == p["unite"]
                                                       and abs(v["valeur"] - p["valeur"]) <= tol for v in valeurs)), None)
            if a is None:
                continue
            notion_a = next(v["cle"].partition("@")[0] for v in valeurs if v["id"] == a and v["unite"] == p["unite"]
                            and abs(v["valeur"] - p["valeur"]) <= tol)
            for bb in designes:
                if bb == a:
                    continue
                n["fausses"] += 1
                vals_b = [v for v in valeurs if v["id"] == bb and v["unite"] == p["unite"]
                          and abs(v["valeur"] - p["valeur"]) <= tol]
                n["acceptees_meme_valeur"] += bool(vals_b)
                n["acceptees_meme_valeur_et_notion"] += any(v["cle"].partition("@")[0] == notion_a for v in vals_b)
    out = dict(n)
    out["part_meme_valeur"] = round(n["acceptees_meme_valeur"] / n["fausses"], 4) if n["fausses"] else None
    out["part_meme_valeur_et_notion"] = (round(n["acceptees_meme_valeur_et_notion"] / n["fausses"], 4)
                                         if n["fausses"] else None)
    d = Path(__file__).resolve().parent / "falsification_paires"
    (d / "auto_designation.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
