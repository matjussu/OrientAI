"""Sonde de l'ordre 2026-11-03-1116, accordée par Jarvis : 8 appels GLM 5.3 au plus, sur des messages rebâtis depuis des traces déjà
jouées, aucune question neuve. Elle dit, avant le banc :
- décision : GLM demande-t-il la seconde série qu'il faut, et que coûte un appel où il n'en demande pas (écrit-il une réponse pour rien) ?
- repasse : un plan sans recherche se rattrape-t-il (V-INF-17.0), et un message qui n'appelle aucune recherche reste-t-il sans recherche ?
Limites : un seul passage par cas ; profil de départ vide dans le système. Lancement : .venv/bin/python docs/un_coup/combo/sondes/sonde_combo.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))

from src.un_coup import eclaireur as ec, eclaireur_combo as ecc   # noqa: E402
from src.un_coup.pipeline import NOTE_DECISION, NOTE_PLAN, NOTE_REPASSE  # noqa: E402
from src.v2 import prompt as prompts  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

M = DEPOT / "results/un_coup/2026-11-02_modeles/tours.jsonl"
R = DEPOT / "results/multiversion/2026-10-30_recette_v2t/v2t__lot_v2.jsonl"
PLAFOND_APPELS = 8


def serie(outils: list[dict]) -> list[dict]:
    """Les outils d'une série, rebâtis en messages : l'appel du modèle, puis chaque résultat rendu."""
    appels, res = [], []
    for k, o in enumerate(outils):
        ident = f"sonde{k:04d}"
        args = o["arguments"] if isinstance(o["arguments"], str) else json.dumps(o["arguments"], ensure_ascii=False)
        appels.append({"id": ident, "type": "function", "function": {"name": o["nom"], "arguments": args}})
        res.append({"role": "tool", "name": o["nom"], "tool_call_id": ident, "content": o.get("texte") or o.get("erreur") or ""})
    return [{"role": "assistant", "content": "", "tool_calls": appels}, *res]


def plan_de(t: dict) -> list[dict]:
    """Les messages du plan d'un tour du bras m : les outils demandés par le plan, plus les lectures d'office qui les suivent."""
    n, out = len(t["trace"]["un_coup"]["plan"]), []
    for o in t["trace"]["outils"]:
        if not o.get("par_le_code") and sum(not x.get("par_le_code") for x in out) == n:
            break
        out.append(o)
    plan = [o for o in out if not o.get("par_le_code")]
    office = [o for o in out if o.get("par_le_code")]
    return serie(plan) + (serie(office) if office else [])


def main() -> int:
    ec._cles()
    service, client, bras = ecc.construire()
    p = bras["ch"]
    m = {t["id"]: t for t in map(json.loads, M.read_text().splitlines()) if t["bras"] == "m"}
    r = {x["id"]: x for x in map(json.loads, R.read_text().splitlines()) if (x.get("turn") or 0) == 0}
    systeme = f"{prompts.systeme(EtatConversation().profil.pour_le_modele(), p.prompt, p.outils.perimetre.phrase())}\n\n" \
              f"{prompts.note_date(p.date_du_jour())}\n\n{NOTE_PLAN}"

    def debut(question):
        return [{"role": "system", "content": systeme}, {"role": "user", "content": question}]

    cas = []
    for q in ("V-INF-05.0", "V-SAN-07.0", "V-MAT-09.0"):
        cas.append((q, "decision", NOTE_DECISION, [*debut(m[q]["question"]), *plan_de(m[q])]))
    cas.append(("V-INF-17.0", "plan_repasse", NOTE_REPASSE, [*debut(m["V-INF-17.0"]["question"]), *plan_de(m["V-INF-17.0"])]))
    for q in ("PRE-01", "PRE-03", "GFA-detresse-prec-006", "DON-06"):
        x = r[q]
        profil = [o for o in x["trace"]["outils"] if o["nom"] == "mettre_a_jour_profil"]
        msgs = debut(x["question"]) + (serie(profil) if profil else [{"role": "assistant", "content": x["answer"]}])
        cas.append((q, "plan_repasse", NOTE_REPASSE, msgs))
    assert len(cas) <= PLAFOND_APPELS

    from src.eval.multiversion.comptage import cout_facture
    sortie, total = [], 0.0
    for nom, role, note, msgs in cas:
        releve = client.nouveau_releve()
        trace = {"appels_modele": []}
        p._t0_tour = time.time()
        t0 = time.time()
        rep, texte = p._appel_role([*msgs, {"role": "user", "content": note}], True, trace, role, None)
        a = trace["appels_modele"][-1]
        f = (releve.fournisseurs or [{}])[-1]
        cout = cout_facture(releve)
        total += cout or 0
        ligne = {"cas": nom, "role": role, "secondes": round(time.time() - t0, 2), "fournisseur": f.get("fournisseur"),
                 "entree": f.get("entree"), "sortie": f.get("sortie"), "raisonnement": a.get("raisonnement"), "cout_usd": cout,
                 "caracteres_texte": len(texte), "texte": texte[:300],
                 "demandes": [{"outil": tc.function.name, "arguments": tc.function.arguments} for tc in rep.tool_calls or []]}
        sortie.append(ligne)
        print(json.dumps(ligne, ensure_ascii=False)[:900], flush=True)
        (ICI / "sonde_combo.json").write_text(json.dumps({"total_usd": round(total, 6), "cas": sortie}, ensure_ascii=False, indent=1) + "\n")
    print("total", round(total, 6), "USD")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
