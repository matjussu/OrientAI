"""Contrôles gratuits par le code du banc commun de la v2u (REGLE.md de ce dossier, section 3), sans modèle ni juge.

Repris du banc de la v2q (`../2026-10-27_banc_v2q/controles_code_v2q.py`), dont les fonctions sont importées telles
quelles ; ce qui change est marqué [v2u] : B = v2u, A = v2t (la référence, jouée le même jour dans ce dossier).
- Durs : D2, D2bis, D3, D5, D6, D7, D8, D9, D11. D4 non applicable au vertical.
- [v2u] Relevés sans décider : D10 (gain en temps RÉEL : à échéance longue, la vitesse se juge en temps normalisé, V1 à V3
  de la règle, dans `attribuer.py`) et D12 (classement de V-SAN-03.0, régression propre à la v2q).
- [v2u] D8 (échéances réelles) reste un contrôle de santé : à échéance longue (600 s), une échéance est une panne.
- [v2u] D7 chez Mistral (31/10, REGLE.md : bancs chez Mistral, Matteo 13923) : `--cerveau mistral` (défaut du banc)
  échange les deux noms du cerveau de la v2q (`zai-glm-5-3` devient le cerveau attendu, `glm-5.3` celui de Scaleway) et
  rend D7 rouge sur tout tour qui touche Scaleway ; `--cerveau scaleway` rend le D7 de la v2q tel quel (essai à blanc).
- [v2u] D11 (profil) est dur : L3b enregistre le profil par le code ; le 2e tour d'une conversation ne doit pas partir
  sans profil plus souvent qu'avec la v2t (au plus A + 1).
Chaque contrôle porte un témoin positif joué dans le même run ; un témoin qui ne rougit pas rend le contrôle NON MESURÉ.
Les témoins de D11 et D12 sont lus sur les traces de l'éclaireur de la v2q (`../2026-10-27_eclaireur_v2q/`, v2q et
v2p), comme au banc de la v2q.

Usage (racine du worktree) :
    .venv/bin/python -I results/multiversion/2026-10-30_banc_commun_v2u/controles_code_v2u.py
    .venv/bin/python -I results/multiversion/2026-10-30_banc_commun_v2u/controles_code_v2u.py --essai <dossier> \
        [--versions <B> <A>]   (essai à blanc sur un autre dossier ; ex. le banc de la v2q, versions v2q v2p)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))


def _module(nom: str, chemin: Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nom] = m
    spec.loader.exec_module(m)
    return m


cq = _module("controles_code_v2q", ICI.parent / "2026-10-27_banc_v2q/controles_code_v2q.py")
DURS = ("D2", "D2bis", "D3", "D5", "D6", "D7", "D8", "D9", "D11")
RELEVES = ("D10", "D12")
_lire_v2q = cq.lire


def _lire(dossier: Path, version: str) -> list[dict]:
    """Les témoins de D11 et D12 sont sur l'éclaireur de la v2q, dont les fichiers portent v2q et v2p : B et A y sont
    lus sous ces noms. Ailleurs, lecture inchangée."""
    if Path(dossier) == cq.TEMOIN_ECLAIREUR:
        version = {cq.VERSION: "v2q", cq.REF: "v2p"}.get(version, version)
    return _lire_v2q(dossier, version)


cq.lire = _lire


def main(dossier: Path = ICI, essai: bool = False, versions: tuple[str, str] = ("v2u", "v2t"),
         sortie: Path | None = None, cerveau_banc: str = "mistral") -> dict:
    # Les fonctions de la v2q nomment les deux versions par ces globales (clés des sorties de D7, D10, D11, D12).
    cq.VERSION, cq.REF = versions
    # D7 : le cerveau attendu et l'autre (noms relevés par le client, `comptage.py`, sonde du 26/10).
    cq.CERVEAU, cq.SECOURS_MISTRAL = ("zai-glm-5-3", "glm-5.3") if cerveau_banc == "mistral" else ("glm-5.3", "zai-glm-5-3")
    res = cq.main(dossier, essai=essai, sortie=ICI / "_brut.json")
    if cerveau_banc == "mistral" and res["D7"]["tenu"] is True:
        # Chez Mistral, un appel servi par Scaleway n'est pas un « secours » toléré : D7 rouge.
        res["D7"]["tenu"] = not res["D7"][cq.VERSION]["secours_chez_mistral"]
    res["D7"]["cerveau_banc"] = cerveau_banc
    (ICI / "_brut.json").unlink()
    res["methode"] = __doc__
    res["resume"] = {k: res[k]["tenu"] for k in DURS + ("D4",)}
    res["releves"] = {k: res[k] for k in RELEVES}
    res["temoins_tous_verts"] = all(all(v.values()) for k, v in res["temoins"].items() if k in DURS)
    res["durs_tenus"] = all(v is True or v == "non applicable" for v in res["resume"].values())
    nom = f"controles_code_v2u_essai_{dossier.name}.json" if essai else "controles_code_v2u.json"
    (sortie or ICI / nom).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--essai", default=None, help="dossier d'un essai à blanc")
    ap.add_argument("--versions", nargs=2, default=("v2u", "v2t"), metavar=("B", "A"))
    ap.add_argument("--cerveau", choices=("mistral", "scaleway"), default="mistral")
    a = ap.parse_args()
    r = (main(Path(a.essai), essai=True, versions=tuple(a.versions), cerveau_banc=a.cerveau) if a.essai
         else main(versions=tuple(a.versions), cerveau_banc=a.cerveau))
    print(json.dumps({"resume": r["resume"], "temoins_tous_verts": r["temoins_tous_verts"], "durs_tenus": r["durs_tenus"]},
                     ensure_ascii=False, indent=1, default=str))
