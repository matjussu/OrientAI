"""Écrit les vecteurs V12 à V15 (CONTRAT-forme-lotB v1.0, section 3.4) dans docs/prod/vecteurs_sse_v2.json.

    python docs/forme/mesures/vecteurs_lotB.py

Chaque flux est celui que la route émet sur le scénario de `tests/api/scenarios_forme.py`, `latency_ms` figée. Le
fichier est ensuite le contrat : `tests/api/test_forme_route.py` exige le même flux octet pour octet, et le front le
rejoue sur son client (copie gardée par sha256). Relire le diff du fichier avant de le commiter : écrire un vecteur
depuis le code ne prouve rien sur le code, c'est la relecture et les leviers qui le font.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
os.environ.pop("ORIENTIA_SABOTAGE_PROD", None)
os.environ.pop("ORIENTIA_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from src.api import server  # noqa: E402
from src.api import v2 as sv2  # noqa: E402
from src.v2.conversations import Memoire  # noqa: E402
from tests.api.scenarios_forme import CID, SCENARIOS, OutilsMiniature, base_miniature  # noqa: E402
from tests.api.test_forme_route import LATENCE_FIGEE, ClientFaux, PipelineScenario  # noqa: E402

FICHIER = RACINE / "docs/prod/vecteurs_sse_v2.json"
TEXTES = {
    "V12": {"nom": "liste : 3 formations Parcoursup designees",
            "back": "etape et etape_fin alternees, sources dedoublonnee (sources_ids), formations (1 bloc liste, au plus 3 chiffres par formation), token sans marqueur, done.verification",
            "front_actuel": "ignore etape_fin et formations (types inconnus), ignore done.verification (z.object sans strict) ; affiche le texte seul, enregistre un message non vide",
            "front_v2": "reflet sur une ligne pendant l'attente, puis 'Verifie sur 3 fiches officielles' replie ; liste de 3 sous le texte ; message stocke avec formations et verification"},
    "V13": {"nom": "tableau Parcoursup et liste MonMaster, tableau du modele remplace",
            "back": "formations : 2 blocs (parcoursup tableau de 7, monmaster liste de 2), tableaux_remplaces [0]",
            "front_actuel": "texte seul, avec le tableau ecrit par le modele",
            "front_v2": "deux blocs titres ; le tableau 0 du markdown est masque et le bloc Parcoursup est affiche a sa place ; tableau triable"},
    "V14": {"nom": "etape en erreur puis absence affirmee",
            "back": "etape_fin avec erreur filtre_invalide et texte 'recherche refusee, je la reformule' ; pas de trame formations ; done.verification.ouvrir = true",
            "front_actuel": "texte seul",
            "front_v2": "l'etape en erreur est dite comme telle ; 'Verifie' ouvert d'office ; pas de bloc"},
    "V15": {"nom": "flux V12 contre le client de prod inchange",
            "back": "identique a V12",
            "front_actuel": "reponse affichee, message assistant enregistre non vide, flux termine par done : la bascule back reste reversible sans toucher au client",
            "front_v2": "sans objet (voir V12)"},
}


def jouer(vid: str) -> list[str]:
    fabrique, question, k = SCENARIOS[vid]
    con = base_miniature()
    server._rate_buckets.clear()
    server._v2 = sv2.ServiceV2(outils=OutilsMiniature(con), fabriquer=lambda: (ClientFaux(), PipelineScenario(fabrique())),
                               memoire=Memoire(), empreinte={})
    r = TestClient(server.app).post("/v2/answer/stream", json={"question": question, "conversation_id": CID.format(k)})
    out = []
    for b in r.text.split("\n\n"):
        if b.startswith("data: "):
            t = json.loads(b[len("data: "):])
            if t["type"] == "done":
                t["latency_ms"] = LATENCE_FIGEE
            out.append("data: " + json.dumps(t, ensure_ascii=False))
    return out


def main() -> None:
    d = json.loads(FICHIER.read_text(encoding="utf-8"))
    d["contrat"] = "docs/prod/CONTRAT-interface-v2.md v1.1 (ajouts du lot B : docs/forme/CONTRAT-forme-lotB.md, section 3)"
    vecteurs = [v for v in d["vecteurs"] if v["id"] not in TEXTES]
    for v in vecteurs:
        if v["id"] == "V9":
            v["back"] = ("base absente, empreinte fausse ou levier de sabotage pose : le v2 refuse de servir ; le v1 est "
                         "retire depuis le lot 3 (01/10), plus rien ne repond a sa place")
    flux = {vid: jouer(vid) for vid in ("V12", "V13", "V14")}
    flux["V15"] = flux["V12"]
    for vid in ("V12", "V13", "V14", "V15"):
        fabrique, question, k = SCENARIOS.get(vid, SCENARIOS["V12"])
        vecteurs.append({"id": vid, "nom": TEXTES[vid]["nom"],
                         "requete": {"question": question, "conversation_id": CID.format(k)},
                         "flux": flux[vid], "back": TEXTES[vid]["back"], "front_actuel": TEXTES[vid]["front_actuel"],
                         "front_v2": TEXTES[vid]["front_v2"]})
    d["vecteurs"] = vecteurs
    FICHIER.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{FICHIER.relative_to(RACINE)} : {len(vecteurs)} vecteurs")


if __name__ == "__main__":
    main()
