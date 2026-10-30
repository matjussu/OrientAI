"""Chantier vitesse, L3 : les vérifications qui demandent la base v2t, en un seul passage (tour de Jarvis). 0 USD.

Lancé par `tour_verifications.sh` (copie de la base, empreintes avant et après, gardes) ; ORIENTIA_BASE_C_PATH = la copie.
1. M3, M2 (Montreuil, sans rayon), M4 (salaire) : les tests `base` de tests/test_vitesse_lot3.py (lancés par le .sh).
2. M4 : où vit le salaire médian dans une fiche de master (clés de `valeurs`, et autres clés de la fiche).
3. L3b : la commune lisible par le code ? Règle candidate (un nom propre après « à », « vers », « près de »…, résolu
   par `trouver_commune` en un seul candidat) contre la commune enregistrée par le modèle dans les 165 tours.
4. M2 : sigles de `suites` (MIASHS, TSI), couverts sous un autre nom ?
5. Démarrage de la v2u : `demarrer()` tel quel (refus attendu sur le seul `src_v2_sha`, relevé après), puis avec
   l'empreinte de l'arbre posée en mémoire (sonde, aucun fichier touché).
Sortie : `tour_verifications.txt`.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))
from src.base_c import outils as bc  # noqa: E402
from src.v2.outils import Outils  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

BASE = os.environ["ORIENTIA_BASE_C_PATH"]
TRACES = Path("/home/matteo_linux/projets/OrientIA-wt-vitesse2/results/multiversion")
JEUX = ["2026-10-27_banc_v2q/v2p__vertical.jsonl", "2026-10-27_eclaireur_v2q/v2p__vertical.jsonl",
        "2026-10-29_capture_reflexion/v2r__vertical.jsonl", "2026-10-29_eclaireur_voie_b/v2r__vertical.jsonl",
        "2026-10-29_recette_lot_chiffres/v2r__vertical.jsonl", "2026-10-29_eclaireur_voie_b_2/v2s__vertical.jsonl"]
out: list[str] = []


def outils() -> Outils:
    o = Outils(chemin_base=BASE, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    o.activer_vitesse3()
    return o


def salaire(o: Outils) -> None:
    out.append("\n## 2. M4 : où vit le salaire médian d'un master\n")
    r = o.executer("chercher_masters", json.dumps({"mention_contient": "MIAGE"}), EtatConversation())
    vus = 0
    for i in r.ids[:8]:
        fi = bc.lire_fiche(o.base, i)
        cles = [k for k in fi["valeurs"] if "salaire" in k]
        autres = [k for k in fi if k != "valeurs" and "insertion" in k.lower()]
        out.append(f"{i} : clés de valeurs avec « salaire » {cles} ; autres clés de la fiche avec « insertion » {autres}")
        vus += bool(cles)
    out.append(f"Fiches de master (sur {min(8, len(r.ids))}) dont `valeurs` porte un salaire : {vus}")


def _norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


CANDIDAT = re.compile(r"(?:\b(?:à|a|vers|près de|pres de|sur|de)\s+)((?:[A-ZÉÈ][\w'’-]+)(?:[ -](?:sur|en|de|la|le|les|"
                      r"d'|[A-ZÉÈ][\w'’-]+))*)")


def commune(o: Outils) -> None:
    out.append("\n## 3. L3b : la commune lue par le code, contre celle du modèle (165 tours)\n")
    c = Counter()
    ex = []
    for f in JEUX:
        for ligne in map(json.loads, (TRACES / f).open(encoding="utf-8")):
            t = ligne.get("trace") or {}
            ref = None
            for x in t.get("outils") or []:
                if x["nom"] == "mettre_a_jour_profil":
                    a = x["arguments"]
                    a = json.loads(a) if isinstance(a, str) else (a or {})
                    ref = a.get("commune") or ref
            ref = ref or (t.get("profil_avant") or {}).get("commune")
            texte = " ".join([h.get("content", "") for h in ligne.get("history") or [] if h.get("role") == "user"]
                             + [ligne.get("question") or ""])
            lues = []
            for m in CANDIDAT.finditer(texte):
                cands = bc.trouver_commune(o.base, m.group(1))
                if len(cands) == 1:
                    lues.append(cands[0]["nom"])
            lu = lues[0] if lues else None
            if ref and lu:
                k = "accord" if _norme(ref).split()[0] in _norme(lu) or _norme(lu) in _norme(ref) else "désaccord"
            else:
                k = "manqué" if ref else ("en plus" if lu else "aucun des deux")
            c[k] += 1
            if k in ("désaccord", "en plus", "manqué") and len(ex) < 12:
                ex.append(f"  [{k}] {ligne['id']}.{ligne['turn']} modèle={ref!r} code={lu!r} « {texte[:80]} »")
    out.append(", ".join(f"{k} {v}" for k, v in c.most_common()))
    out.extend(ex)


def sigles(o: Outils) -> None:
    out.append("\n## 4. M2 : sigles de suites\n")
    for m in ("MIASHS", "Mathématiques et informatique appliquées aux sciences humaines et sociales", "TSI",
              "CPGE TSI"):
        r = o.executer("suites", json.dumps({"mention": m}), EtatConversation())
        out.append(f"« {m} » : {'ERREUR ' if r.erreur else ''}{(r.texte or '')[:220]!r}")


def demarrage() -> None:
    out.append("\n## 5. Démarrage de la v2u\n")
    from src.api import v2 as sv2
    try:
        sv2.demarrer()
        out.append("tel quel : DÉMARRE")
    except Exception as e:  # noqa: BLE001 - le refus est la mesure
        out.append(f"tel quel : refus {type(e).__name__} : {str(e)[:200]}")
    sv2.ATTENDU_V2U["src_v2_sha"] = sv2.sha_src_v2()          # sonde en mémoire : l'empreinte de l'arbre
    try:
        s = sv2.demarrer()
        out.append(f"avec l'empreinte de l'arbre ({sv2.ATTENDU_V2U['src_v2_sha']}) : DÉMARRE ; "
                   f"empreinte servie {getattr(s, 'empreinte', None)}")
    except Exception as e:  # noqa: BLE001
        out.append(f"avec l'empreinte de l'arbre : refus {type(e).__name__} : {str(e)[:300]}")


def main() -> None:
    out.append("# Vérifications du lot L3 sur la base v2t\n")
    o = outils()
    salaire(o)
    commune(o)
    sigles(o)
    demarrage()
    (ICI / "tour_verifications.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
