"""Témoin de l'ordre 2026-11-03-1116 (règle 9 : une garantie prouve qu'elle sait échouer) : les scénarios de V-INF-05.0 et V-INF-17.0,
avec les plans réels du bras m du 02/11, joués sur la VERSION FAUTIVE (pipeline.py de 72bf4a26, lu par `git show`, hors de l'arbre) puis sur la
version corrigée. Aucun appel d'API : les modèles sont des doublures qui rejouent ce que les modèles ont fait.
- Flash, quand il a les outils, demande `lire_fiche {"detail": true}` sans id, comme au banc ; il écrit sinon.
- GLM, quand on lui repasse la main, demande les lectures.
Rouge attendu sur la fautive : Flash a les outils et décide ; aucune fiche d'école lue ; plan de V-INF-17.0 non repassé.
Lancement : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/combo/temoin_version_fautive.py
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

DEPOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(DEPOT))

from src.eval.multiversion import comptage  # noqa: E402
from src.un_coup import eclaireur_modeles as em, pipeline as corrige  # noqa: E402
from src.v2.pipeline import EtatConversation, Pipeline  # noqa: E402
from tests.test_v2 import FiltreFaux, _msg  # noqa: E402
from tests.un_coup.test_eclaireur_modeles import CerveauFaux  # noqa: E402
from tests.un_coup.test_pipeline_un_coup import OutilsTrouve  # noqa: E402

FAUTIF = "72bf4a26"
ECOLES = {"psup:130", "psup:167"}


def version_fautive():
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "pipeline_fautif.py"
        f.write_text(subprocess.run(["git", "show", f"{FAUTIF}:src/un_coup/pipeline.py"], cwd=DEPOT, capture_output=True, text=True, check=True).stdout)
        s = importlib.util.spec_from_file_location("pipeline_fautif", f)
        m = importlib.util.module_from_spec(s)
        sys.modules["pipeline_fautif"] = m
        s.loader.exec_module(m)
    return m


class Flash:
    """Rejoue Flash : avec les outils, la lecture sans id de V-INF-05.0 m ; sans outils, le texte."""

    def __init__(self, avec_outils):
        self.avec_outils, self.demandes, self.chat, self.embeddings = avec_outils, [], self, object()

    def complete(self, **kw):
        self.demandes.append(kw)
        r = _msg(appels=self.avec_outils) if "tools" in kw and self.avec_outils else _msg("Réponse.")
        r.model, r.usage = kw["model"], SimpleNamespace(prompt_tokens=1000, completion_tokens=100)
        return r


class Glm(CerveauFaux):
    """Rejoue GLM : le plan réel, puis, si on lui repasse la main, ce qu'il a demandé à la sonde du 03/11."""

    def __init__(self, plan, suite):
        super().__init__([_msg(appels=plan), *[_msg(appels=s) if s else _msg("PRET") for s in suite]])


def jouer(module, plan, question, suite, combo, flash_outils):
    comptage.REFUS = comptage.RegistreRefus()
    brain, flash = Glm(plan, suite), Flash(flash_outils)
    client = em.ClientModeles(brain, flash)
    base = Pipeline(brain, outils=OutilsTrouve(candidats=[{"id": f"psup:x{i}", "score": 1.0} for i in range(10)]), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=em.GLM)
    client.nouveau_releve()
    kw = {"plan_decide": True} if combo else {}
    p = module.PipelineUnCoup.depuis(base, modele_plan=em.GLM, modele_redaction=em.FLASH, effort_redaction="high", client=client, **kw)
    r = p.repondre(question, EtatConversation())
    lus = {i for o in r["trace"]["outils"] if o["nom"] == "lire_fiche" and not o.get("erreur") for i in (o["arguments"].get("ids") or [])}
    return {"flash_a_les_outils": any("tools" in d for d in flash.demandes), "appels_glm": len(brain.sdk.demandes),
            "roles": [a["role"] for a in r["trace"]["appels_modele"]], "ecoles_lues": sorted(lus & ECOLES),
            "outils": [o["nom"] for o in r["trace"]["outils"]]}


def main() -> int:
    tours = {t["id"]: t for t in map(json.loads, (DEPOT / "results/un_coup/2026-11-02_modeles/tours.jsonl").read_text().splitlines()) if t["bras"] == "m"}
    def plan(q):
        n = len(tours[q]["trace"]["un_coup"]["plan"])
        return [(o["nom"], o["arguments"]) for o in tours[q]["trace"]["outils"] if not o.get("par_le_code")][:n]
    p5, p17 = plan("V-INF-05.0"), plan("V-INF-17.0")
    assert [n for n, _ in p17] == ["mettre_a_jour_profil"] and "trouver_formation" in [n for n, _ in p5], "le témoin n'a pas lu les vrais plans"
    sonde = json.loads((Path(__file__).parent / "sondes/sonde_combo.json").read_text())["cas"]
    lire = [(d["outil"], json.loads(d["arguments"])) for d in sonde[0]["demandes"]]
    repasse = [(d["outil"], json.loads(d["arguments"])) for d in sonde[3]["demandes"]]
    assert lire and repasse, "la sonde n'a rien demandé : le témoin ne prouverait rien"
    fautive = version_fautive()
    q5, q17 = tours["V-INF-05.0"]["question"], tours["V-INF-17.0"]["question"]
    res = {"fautive V-INF-05.0": jouer(fautive, p5, q5, [lire], False, [("lire_fiche", {"detail": True})]),
           "corrigée V-INF-05.0": jouer(corrige, p5, q5, [lire], True, [("lire_fiche", {"detail": True})]),
           "fautive V-INF-17.0": jouer(fautive, p17, q17, [repasse], False, []),
           "corrigée V-INF-17.0": jouer(corrige, p17, q17, [repasse, None], True, [])}
    for k, v in res.items():
        print(k, json.dumps(v, ensure_ascii=False))
    a, b, c, d = res.values()
    temoins = {"fautive : Flash a les outils (rouge)": a["flash_a_les_outils"], "fautive : aucune école lue (rouge)": not a["ecoles_lues"],
               "corrigée : Flash sans outils": not b["flash_a_les_outils"], "corrigée : écoles lues": b["ecoles_lues"] == sorted(ECOLES),
               "fautive : plan sans recherche non repassé (rouge)": "plan_repasse" not in c["roles"] and c["outils"] == ["mettre_a_jour_profil"],
               "corrigée : repasse et recherche": "plan_repasse" in d["roles"] and "chercher_connaissance" in d["outils"]}
    for k, v in temoins.items():
        print(("OK " if v else "NON"), k)
    return 0 if all(temoins.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
