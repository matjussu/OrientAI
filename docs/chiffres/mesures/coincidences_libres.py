"""Suite de `faux_positifs_libres.py` : parmi les chiffres « fiche_sans_marqueur » (adossés à une valeur de formation,
sans marqueur porteur dans leur phrase), lesquels pourraient être des coïncidences (compte, répartition ou calcul du
modèle qui tombe sur une valeur) ? Suspect = aucune formation porteuse n'est désignée dans le texte de la réponse, et
aucun de ses lieux (commune, site, établissement) n'est écrit dans la ligne ni dans les 3 lignes au-dessus. Les suspects
sont relus à la main (`coincidences_libres.json`). 0 USD.

Usage : .venv/bin/python docs/chiffres/mesures/coincidences_libres.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
import faux_positifs_libres as fp  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402
from src.v2.outils import Outils  # noqa: E402


def _n(t: str) -> str:
    return " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", ch.norme(t).replace("-", " "))) + " "


def main() -> int:
    par_id = Outils().par_id
    convs = edl.corpus()
    vus: set[str] = set()
    n = Counter()
    suspects = []
    for (fichier, cid), tours in sorted(convs.items()):
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            b = [y for y in (t.get("brouillons") or []) if y]
            if not b or x.get("version") not in fp.VERSIONS or b[0] in vus:
                continue
            vus.add(b[0])
            servi = fp._sans_marqueurs((x.get("answer") or "").split("\nSources :")[0])
            eleve = vf.chiffres_eleve(edl.messages_eleve(x))
            designes = set(MARQUEUR.findall(b[-1]))
            lignes = b[-1].split("\n")
            for k, ligne in enumerate(lignes):
                if not fp._sans_marqueurs(ligne) or fp._sans_marqueurs(ligne) not in servi:
                    continue
                contexte = _n(" ".join(lignes[max(0, k - 3):k + 1]))
                for c in ch.libres(ligne, valeurs, eleve):
                    if not c.get("porteurs"):
                        continue
                    n["chiffres_adosses_formation"] += 1
                    ids = {p["id"] for p in c["porteurs"]}
                    if ids & designes:
                        n["porteur_designe_dans_la_reponse"] += 1
                        continue
                    nomme = any(f" {l} " in contexte for i in ids if i in par_id for l in ch.lieux(par_id[i]))
                    nomme = nomme or any(_n(par_id[i].get("etablissement") or "").strip() in contexte
                                         for i in ids if i in par_id and par_id[i].get("etablissement"))
                    if nomme:
                        n["porteur_nomme_par_son_lieu"] += 1
                        continue
                    n["suspects"] += 1
                    suspects.append({"version": x.get("version"), "conv": cid, "tour": x.get("turn"),
                                     "valeur": c["valeur"], "unite": c["unite"],
                                     "cles": sorted({p["cle"] for p in c["porteurs"]})[:3],
                                     "ligne": ligne.strip()[:300]})
    out = Path(__file__).resolve().parent / "faux_positifs_libres"
    out.mkdir(exist_ok=True)
    (out / "coincidences_libres.json").write_text(json.dumps({"compteurs": dict(n), "suspects": suspects},
                                                             ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dict(n), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
