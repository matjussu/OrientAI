"""Fiche d'école, variante B : témoin de prod du moteur, sur la réponse ENTIÈRE (ordre 2026-11-21-1625).

Leçon du témoin du 22/11 au matin (Jarvis) : un critère qui ne regarde qu'un outil ou qu'une sous-chaîne peut rester vert
sur le moteur d'avant. Ici, chaque critère porte sur tout le corps JSON, parcouru récursivement :
- /v2/fiches : une clé nommée EXACTEMENT `ecole` (pas `selon_ecole`) existe sur psup:26156, en version 2, mode
  `reference`, avec le titre et les quatre premiers champs de l'oracle (vecteurs.json) ; et aucune clé `ecole` sur
  psup:25821 (fiche publique) ;
- /health : une clé `fiche_ecole` en DERNIER, `actif: true`, `fichier` égal à l'empreinte du fichier de référence du
  commit déployé ; `v2.src_v2_sha` inchangé ; `v2` avant `mistral_cle`.
Sur le moteur d'avant, aucune clé `ecole` ni `fiche_ecole` n'existe nulle part dans ces corps : le témoin y est rouge.

Usage : python docs/catalogue/v3b/fiche_ecole_b/temoin_prod.py <fiches.json> <health.json> [<empreinte du fichier de référence>]
Sortie : une ligne par critère, puis VERT ou ROUGE ; code 0 seulement si tout est vert.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

VECTEURS = {v["id"]: v for v in json.loads((Path(__file__).with_name("vecteurs.json")).read_text(encoding="utf-8"))["vecteurs"]}
SRC_V2_SHA = "48e853905c25"


def cles(o, chemin=""):
    """Toutes les clés du corps, à toute profondeur, avec leur chemin."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield k, f"{chemin}.{k}"
            yield from cles(v, f"{chemin}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from cles(v, f"{chemin}[{i}]")


def verifier(fiches: dict, health: dict, ref_sha: str | None) -> list[tuple[bool, str]]:
    out = []
    par_id = {f.get("id"): f for f in fiches.get("fiches", [])}
    essec, publique = par_id.get("psup:26156") or {}, par_id.get("psup:25821") or {}
    chemins = [c for k, c in cles(essec) if k == "ecole"]
    out.append((chemins == [".ecole"], f"psup:26156 : une seule clé `ecole`, à la racine de la fiche ({chemins or 'aucune'})"))
    e, o = essec.get("ecole") or {}, VECTEURS["psup:26156"]["ecole"]
    out.append((e.get("version") == "3" and e.get("mode") == "reference", f"psup:26156 : version {e.get('version')}, mode {e.get('mode')}"))
    for k in ("titre", "reconnaissance", "niveau", "devenir"):
        out.append((e.get(k) == o[k], f"psup:26156 : `{k}` identique à l'oracle"))
    out.append((bool(publique) and not any(k == "ecole" for k, _ in cles(publique)), "psup:25821 : présente, et aucune clé `ecole`"))
    ordre = list(health)
    fe = health.get("fiche_ecole") or {}
    out.append((bool(ordre) and ordre[-1] == "fiche_ecole", f"/health : `fiche_ecole` en dernier ({ordre[-1] if ordre else 'vide'})"))
    out.append((fe.get("actif") is True and fe.get("base_attendue") == "6c6761484548", f"/health : fiche_ecole actif ({fe})"))
    if ref_sha:
        out.append((fe.get("fichier") == ref_sha, f"/health : fichier lu {fe.get('fichier')} = fichier du commit déployé {ref_sha}"))
    v2 = health.get("v2") or {}
    out.append((str(v2.get("src_v2_sha", "")).startswith(SRC_V2_SHA), f"/health : src_v2_sha {v2.get('src_v2_sha')}"))
    out.append(("v2" in ordre and "mistral_cle" in ordre and ordre.index("v2") < ordre.index("mistral_cle"), "/health : `v2` avant `mistral_cle`"))
    return out


def main() -> None:
    fiches = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    health = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    res = verifier(fiches, health, sys.argv[3] if len(sys.argv) > 3 else None)
    for ok, t in res:
        print(("OK   " if ok else "ROUGE ") + t)
    vert = all(ok for ok, _ in res)
    print("VERT" if vert else "ROUGE")
    sys.exit(0 if vert else 1)


if __name__ == "__main__":
    main()
