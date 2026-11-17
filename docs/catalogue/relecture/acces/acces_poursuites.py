"""Test d'accès hors ligne, poursuites Onisep : 5 départs du tirage, mots d'un élève -> trouver_formation -> lire_fiche."""
import json, re, sys
from pathlib import Path
from src.v2.outils import Outils
base = Path(sys.argv[1])
o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_perimetre()
CAS = [("BTS comptabilité et gestion", "Lyon"), ("BTS SIO", "Lille"), ("licence de droit", "Bordeaux"),
       ("BUT MMI", "Toulouse"), ("BTS maintenance des systèmes", "Nantes")]
out = []
for texte, commune in CAS:
    r = o.executer("trouver_formation", {"texte": texte, "commune": commune})
    # Le candidat que l'élève désigne : le premier dont la ligne de résultat nomme le diplôme demandé (pas un PASS
    # « option droit » rendu en tête pour « licence de droit »), sinon le premier.
    lignes_r = [l for l in r.texte.splitlines() if re.search(r"\[(?:psup|psup_app|mm|univ):", l)]
    voulu = {"licence de droit": "Licence - Droit"}.get(texte)
    choisie = next((l for l in lignes_r if voulu and voulu in l), lignes_r[0] if lignes_r else "")
    ids = re.findall(r"\[((?:psup|psup_app|mm|univ):[^\]]+)\]", choisie)
    fid = ids[0] if ids else None
    ess = o.executer("lire_fiche", {"id": fid}).texte if fid else ""
    det = o.executer("lire_fiche", {"id": fid, "detail": True}).texte if fid else ""
    l_ess = [l for l in ess.splitlines() if "Onisep" in l]
    l_det = [l for l in det.splitlines() if "Onisep" in l]
    out.append({"texte": texte, "commune": commune, "fiche": fid, "entete": ess.splitlines()[0] if ess else None,
                "essentiel": l_ess, "detail": l_det, "vert": bool(fid and l_ess and l_det)})
    print(("VERT " if out[-1]["vert"] else "ROUGE"), texte, "|", fid, "|", (ess.splitlines()[0] if ess else "")[:90])
    for l in l_ess + l_det: print("     ", l[:600])
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
