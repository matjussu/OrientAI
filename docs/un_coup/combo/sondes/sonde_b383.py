"""Preuve réelle du chemin de B383 (avenant 14101, appel accordé par Jarvis) : UN appel à Large 4, rédaction seule, sans outils, sur les messages
rebâtis du vrai plan à 6 recherches de V-INF-20.0 l4 du 02/11, avec la consigne que donne maintenant `note_de_redaction`. Le rejeu du tour réel n'a pas
exercé ce chemin : son plan n'a demandé que 3 recherches. Limite : profil de départ vide dans le système ; un seul passage.
Lancement, après la fin du bras l4 : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/combo/sondes/sonde_b383.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))
sys.path.insert(0, str(ICI))

from sonde_combo import serie  # noqa: E402
from src.un_coup import eclaireur as ec, eclaireur_combo as ecc  # noqa: E402
from src.un_coup.pipeline import NOTE_PLAN, consigne, note_de_redaction  # noqa: E402
from src.v2 import prompt as prompts  # noqa: E402
from src.v2.pipeline import PLAFOND_OUTILS, EtatConversation  # noqa: E402


def main() -> int:
    t = next(x for x in map(json.loads, (DEPOT / "results/un_coup/2026-11-02_modeles/tours.jsonl").read_text().splitlines())
             if x["id"] == "V-INF-20.0" and x["bras"] == "l4")
    plan = [o for o in t["trace"]["outils"] if o.get("execute") and not o.get("par_le_code")]
    office = [o for o in t["trace"]["outils"] if o.get("par_le_code")]
    assert len(plan) == 6 and not (t.get("reponse") or "").strip(), "ce n'est pas le tour vide du 02/11"
    assert t["appels"][1]["role"] == "redaction" and t["appels"][1]["outils_permis"] is False, "la rédaction du 02/11 avait les outils"
    ec._cles()
    _, client, bras = ecc.construire()
    p = bras[ecc.LARGE4]
    note = note_de_redaction({"recherches": PLAFOND_OUTILS})
    systeme = f"{prompts.systeme(EtatConversation().profil.pour_le_modele(), p.prompt, p.outils.perimetre.phrase())}\n\n" \
              f"{prompts.note_date(p.date_du_jour())}\n\n{NOTE_PLAN}"
    msgs = [{"role": "system", "content": systeme}, {"role": "user", "content": t["question"]}, *serie(plan), *(serie(office) if office else []),
            {"role": "user", "content": consigne(note)}]
    from src.eval.multiversion.comptage import cout_facture
    releve = client.nouveau_releve()
    trace = {"appels_modele": []}
    p._t0_tour = t0 = time.time()
    rep, texte = p._appel_role(msgs, False, trace, "redaction", p.effort_redaction)
    f = (releve.fournisseurs or [{}])[-1]
    ligne = {"cas": "V-INF-20.0, plan réel à 6 recherches du 02/11", "secondes": round(time.time() - t0, 2), "fournisseur": f.get("fournisseur"), "modele": trace["appels_modele"][-1].get("modele_rendu"),
             "entree": f.get("entree"), "cache": f.get("cache"), "sortie": f.get("sortie"), "cout_usd": cout_facture(releve), "outils_declares": False,
             "appels_d_outils": [tc.function.name for tc in rep.tool_calls or []], "caracteres_texte": len(texte), "texte": texte}
    (ICI / "sonde_b383.json").write_text(json.dumps(ligne, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: v for k, v in ligne.items() if k != "texte"}, ensure_ascii=False))
    print(texte[:500])
    return 0 if texte.strip() and not rep.tool_calls else 1


if __name__ == "__main__":
    raise SystemExit(main())
