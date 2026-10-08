"""Correctif de la règle B17 (critère `docs/couverture/b16_b17/CRITERE-correctif-b17.md`, section 3) : rejeu hors ligne.

Pour chaque conversation M3 et M5 du rebanc archivé, l'état est reconstruit en rejouant, dans l'ordre, les appels
d'outil archivés de ses tours sur la base du lot. Puis `verifier` et `mal_nommes` sont lancés sur chaque brouillon,
avec le code `src/` du dossier passé en argument (code d'avant, ou code corrigé). Aucun modèle, aucun réseau.

Sortie : pour chaque brouillon, les chiffres relevés par la règle du prédécesseur. Avec `--temoin`, le brouillon de
P1 M3.1 est aussi rejoué avec une phrase d'introduction qui ne nomme plus le SN (R3).

Suite du rebanc (critère `CRITERE-suite-rebanc.md`, A.2) : `--mini` ajoute les archives du mini rebanc
(`reponses_rebanc_b17corr_*`), et pour chacun de leurs brouillons les relevés archivés (`verifications[k].mal_nommes`,
même filtre), qui servent au témoin S1.

`--toutes` rejoue toutes les conversations, pas seulement M3 et M5 (arbitrage de Jarvis sur la variante « gras puis
deux-points » : ses 18 lignes dans les archives du lot, dont 12 hors M3/M5).

    python3 -I docs/couverture/b16_b17/mesures/rejeu_b17.py <racine_code> <base.sqlite> [--temoin] [--mini] [--toutes]
"""
import ast
import json
import sys

racine, base = sys.argv[1:3]
temoin = "--temoin" in sys.argv
mini = "--mini" in sys.argv
toutes = "--toutes" in sys.argv
sys.path.insert(0, racine)
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.outils import Outils  # noqa: E402
from src.v2.pipeline import EtatConversation, noter_resultat  # noqa: E402

assert vf.__file__.startswith(racine), vf.__file__
D = "results/demo/2026-10-08-b16-b17-rebanc"
INTRO_AVEC_SN = "Ces chiffres concernent le BTS Systèmes numériques option A « informatique et réseaux », le prédécesseur du BTS CIEL option A (dernière session en 2024) :"
INTRO_SANS_SN = "Ces chiffres concernent ce BTS :"
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)


def predecesseur(texte, etat):
    v = vf.verifier(texte, etat.valeurs, vf.chiffres_eleve([]))
    return [m for m in vf.mal_nommes(texte, v["adosses"], etat.valeurs) if "systèmes numériques" in m["faute"]]


def archives(prefixe, k, t):
    """Relevés de la règle du prédécesseur archivés pour le brouillon k (le pipeline les écrit en repr de dict)."""
    v = (t.get("verifications") or [])[k] if k < len(t.get("verifications") or []) else {}
    rel = [ast.literal_eval(m) if isinstance(m, str) else m for m in v.get("mal_nommes") or []]
    return [(m["valeur"], m["ligne"][:90]) for m in rel if "systèmes numériques" in m["faute"]]


out = {"code": vf.__file__, "base": base, "brouillons": []}
for prefixe, p in [("b16b17", p) for p in (1, 2, 3)] + ([("b17corr", p) for p in (1, 2, 3)] if mini else []):
    r = json.load(open(f"{D}/reponses_rebanc_{prefixe}_v2i_passe{p}.json", encoding="utf-8"))
    for c in r["conversations"]:
        if c["id"] not in ("M3", "M5") and not toutes:
            continue
        etat = EtatConversation()
        for t in c["tours"]:
            for x in t.get("outils") or []:
                if x.get("execute") is False:
                    continue
                a = x.get("arguments") or {}
                a = a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)
                noter_resultat(x["nom"], o.executer(x["nom"], a, etat), etat, fil=True, metiers=True)
            for k, b in enumerate(t.get("brouillons") or []):
                rel = predecesseur(b, etat)
                x = {"tour": f"P{p} {c['id']}.{t['message']}", "brouillon": k + 1,
                     "releves": [(m["valeur"], m["ligne"][:90]) for m in rel]}
                if mini:
                    x = {"archive": prefixe, **x}
                    if prefixe == "b17corr":
                        x["releves_archives"] = archives(prefixe, k, t)
                out["brouillons"].append(x)
                if temoin and prefixe == "b16b17" and (p, c["id"], t["message"], k) == (1, "M3", 1, 0):
                    assert INTRO_AVEC_SN in b, "phrase d'introduction du témoin introuvable"
                    sans = b.replace(INTRO_AVEC_SN, INTRO_SANS_SN)
                    out["temoin_intro_sans_sn"] = [(m["valeur"], m["ligne"][:90]) for m in predecesseur(sans, etat)]
out["brouillons_releves"] = sum(1 for x in out["brouillons"] if x["releves"])
print(json.dumps(out, ensure_ascii=False, indent=1))
