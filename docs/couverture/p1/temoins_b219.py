"""B219 (train P1, ordre 2026-10-27-1915) : témoins des tests de rendu re-tirés de la base L3 par script (règle 13 iii),
jamais tapés. Un témoin choisi sur la v2p qui ne remplit plus sa condition sur la base L3 est remplacé par le premier
(ordre alphabétique) qui la remplit. Hors ligne, lecture seule.

    unshare -rn python docs/couverture/p1/temoins_b219.py <base.sqlite> <sortie.json>
"""
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2.outils import Outils  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402


def main(base: str, sortie: str) -> int:
    o = Outils(chemin_base=base, conversation=True, fil=True)
    o.activer_metiers()                                   # le rendu v0.5, celui que lit test_metiers_v05
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    # Toutes les mentions de diplôme national, demandées comme l'élève les écrit (niveau puis libellé) ; un libellé qui
    # porte déjà son niveau (lot 4 : « BTS ... ») est pris tel quel.
    mentions = sorted({lib if lib.split()[0].lower() == n.split(":")[1] else f"{n.split(':')[1]} {lib}"
                       for n, lib in con.execute("SELECT noeud_id, libelle FROM noeud WHERE type_noeud = "
                                                 "'diplome_national'")})
    # test_mineur_source_onisep_seulement_si_un_lien_onisep_est_rendu : une mention dont la sortie cite le ministère de
    # l'Éducation nationale et pas l'Onisep (témoin de la v2p : « Sciences biomédicales », relié depuis 13645).
    sans_onisep = []
    for m in mentions:
        r = o.executer("metiers", {"mention": m}, EtatConversation())
        t = r.texte if r.erreur is None else ""
        if "Source : Onisep" not in t and "Source : Ministère de l'Éducation nationale" in t:
            sans_onisep.append(m)
    out = {"base": base, "mentions_men_sans_onisep": sans_onisep}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(mentions), "mentions ;", len(sans_onisep), "sans Onisep, avec le ministère :", sans_onisep[:5])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
