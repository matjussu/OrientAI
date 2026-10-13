"""Ensembles de fiches attendues par les témoins réels de B72 (docs/couverture/b72/PROCEDURE-prod-b72.md, section 5),
extraits de la base servie par les outils eux-mêmes, jamais tapés. Lecture seule, aucun modèle.

    python results/demo/2026-10-13-b72-prod-temoins/attendus.py <base 9b47dad5f5e5>

- orthophonie, ergothérapie, soins infirmiers : fiches du diplôme rendues par `chercher_formations` sur le MÉTIER (le
  mot que l'intitulé porte, donc sans dépendre de B72) près de la ville du témoin ;
- prévention : les fiches que la variante A aurait ajoutées (Formacode 44074 « Prévention éducation santé », hors liste
  blanche), lues dans docs/couverture/b72/out/table_formacode.json : une désignation de l'une d'elles rougit.
"""
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2.outils import Outils  # noqa: E402

base = sys.argv[1]
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)


def proches(metier: str, commune: str, rayon: int) -> list[str]:
    r = o.executer("chercher_formations", {"intitule_contient": metier, "limite": 50,
                                            "pres_de": json.dumps({"commune": commune, "rayon_km": rayon})})
    assert r.erreur is None and r.ids, (metier, commune, r.erreur)
    return sorted(r.ids)


table = json.loads((RACINE / "docs/couverture/b72/out/table_formacode.json").read_text(encoding="utf-8"))
out = {
    "base": Path(base).name,
    "orthophonie_montpellier": proches("orthophoniste", "Montpellier", 150),
    "ergotherapie_lyon": proches("ergothérapeute", "Lyon", 100),
    "soins_infirmiers_lille": proches("infirmier", "Lille", 30),
    "faux_voisins_prevention": sorted(i for i, t in table.items() if any(x.startswith("44074 ") for x in t["formacode"])),
}
(Path(__file__).parent / "attendus.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print({k: (len(v) if isinstance(v, list) else v) for k, v in out.items()})
