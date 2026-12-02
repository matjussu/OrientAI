"""Capture de l'entrée exacte du premier appel au cerveau, par le code de prod, réseau coupé (sonde du chercheur).

Lancé depuis `~/projets/clairiere/moteur` (reflet de la prod), sans réseau :
    cd ~/projets/clairiere/moteur && unshare -rn .venv/bin/python <ce dossier>/capturer.py <ce dossier>

Construit le service v2x comme la prod (`src.api.v2.demarrer()`, base servie), prend le pipeline d'un fil, remplace :
- le client du cerveau par un faux qui enregistre les arguments du premier appel puis arrête le tour ;
- le filtre par un verdict « dans le sujet » (aucun appel) ;
- la date du jour par celle de la séance.
Aucun fichier du moteur n'est modifié ; rien n'est écrit hors de ce dossier. Sortie : `entrees.json`.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

ICI = Path(sys.argv[1]).resolve()
MOTEUR = Path.cwd().resolve()
sys.path.insert(0, str(MOTEUR))
os.environ.setdefault("ORIENTIA_V2_VERSION", "v2x")
os.environ["MISTRAL_API_KEY"] = "hors-ligne"          # jamais utilisée : réseau coupé et client remplacé
LOT4 = ICI.parent
LECTURE = LOT4.parents[2] / "results" / "capacite" / "2026-12-02-lecture-journal-01-12"
LOT_A = [4, 12, 13, 20, 29, 32, 43, 46, 59, 68, 71]   # REGLE.md, section 2


class Capture(BaseException):
    """BaseException : la boucle d'essais de `_appel` attrape `Exception` et rejouerait l'appel."""


def questions():
    rel = {r["n"]: r for r in json.loads((LECTURE / "questions-reliees.json").read_text(encoding="utf-8"))}
    for n in LOT_A:
        yield {"lot": "A", "id": f"n={n}", "question": rel[n]["question"], "jour": "2026-12-01", "history": []}
    for t in json.loads((ICI / "lot_b_reference.json").read_text(encoding="utf-8"))["tours"]:
        yield {"lot": "B", "id": t["id"], "question": t["question"], "jour": "2026-11-02", "history": t["history"]}


def main():
    from src.api import v2
    from src.v2.pipeline import EtatConversation

    service = v2.demarrer()
    _, pipe = service.fabriquer()
    vu = {}

    def complete(**kw):
        vu.clear()
        vu.update(kw)
        raise Capture()

    pipe.client = SimpleNamespace(chat=SimpleNamespace(complete=complete))
    pipe.classifieur = SimpleNamespace(classify=lambda message, history=None: SimpleNamespace(
        label="in_scope", via="sonde", reason="", mal_etre="aucun", motifs=(), encart=None, pre_written_response=None))
    systemes, catalogues, sorties = {}, {}, []
    for q in questions():
        jour = dt.date.fromisoformat(q["jour"])
        pipe.date_du_jour = lambda jour=jour: jour
        etat = EtatConversation()
        etat.historique = list(q["history"])
        try:
            pipe.repondre(q["question"], etat, memoire={})
            raise SystemExit(f"{q['id']} : le tour a fini sans appeler le cerveau")
        except Capture:
            pass
        msgs = vu["messages"]
        assert msgs[0]["role"] == "system" and msgs[-1] == {"role": "user", "content": q["question"]}, q["id"]
        sha = hashlib.sha256(msgs[0]["content"].encode("utf-8")).hexdigest()[:12]
        systemes[sha] = msgs[0]["content"]
        cat = json.dumps(vu.get("tools"), ensure_ascii=False, sort_keys=True)
        sha_cat = hashlib.sha256(cat.encode("utf-8")).hexdigest()[:12]
        catalogues[sha_cat] = vu.get("tools")
        sorties.append({**{k: q[k] for k in ("lot", "id", "question", "jour")}, "systeme_sha": sha,
                        "messages_apres_systeme": msgs[1:], "catalogue_sha": sha_cat, "tool_choice": vu.get("tool_choice"),
                        "model": vu.get("model"), "temperature": vu.get("temperature"),
                        "autres_parametres": sorted(k for k in vu if k not in ("messages", "tools", "tool_choice",
                                                                                "model", "temperature"))})
    json.dump({"moteur": str(MOTEUR), "version": v2.VERSION, "empreinte": service.empreinte, "systemes": systemes,
               "catalogues": catalogues, "entrees": sorties}, (ICI / "entrees.json").open("w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(sorties)} entrées, {len(systemes)} consignes distinctes, version {v2.VERSION}, "
          f"src_v2_sha {service.empreinte.get('src_v2_sha')}, {len(catalogues)} catalogue(s)")


if __name__ == "__main__":
    main()
