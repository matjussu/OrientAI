"""Lot A : sorties pour la relecture indépendante (CONCEPTION-lot-a.md, section 4, et arbitrage 4 de Jarvis du 21/11),
tirées d'un code exporté (`git archive`) et de la base servie, hors ligne. Ce que Claire reçoit est rendu tel quel, par
les outils construits comme le serveur v2w. Graines fixes, écrites dans chaque fichier.

    python -I sorties_relecture.py <racine_code> <base.sqlite> <dossier_scei2025> <dossier_sortie>
"""
import json
import random
import sqlite3
import sys
from collections import Counter
from pathlib import Path

racine, base, d25, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.collect import prepas as cp   # noqa: E402
from src.v2 import prepas as pp        # noqa: E402
from src.v2.outils import Outils       # noqa: E402

GRAINES = (20261121, 20261122)
NEUVES = ("PC", "PT", "TSI", "BCPST", "TB", "TPC")
out = Path(sortie)
out.mkdir(parents=True, exist_ok=True)
o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_memoire(); o.activer_licence_pro(); o.activer_perimetre()
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
S = pp.SCEI["filieres"]
entete = (f"Code : {pp.__file__.replace(racine, '<git archive>')} ; base `{base}` ; SCEI {pp.MILLESIME} ; graines "
          f"{GRAINES}. Produit par docs/catalogue/apres-prepa/lot-a/sorties_relecture.py.\n\n")


def suites(**a) -> str:
    r = o.executer("suites", a)
    return ("ERREUR " if r.erreur else "") + r.texte


# 1. Table voie vers 2e année
L = ["# 1. Voie de 1re année vers 2e année", "", entete,
     "À relire contre `data/procedures/copies/legi-cpge-organisation-1995.txt` (arrêté) et "
     "`data/procedures/copies/esr-cpge-46496.txt` (ministère, l. 50 et 51).", "",
     "| Voie | 2e année(s) | Article | Phrase citée | Complément | Option |", "|---|---|---|---|---|---|"]
for v, x in pp.CHAINE["arrete"]["voies"].items():
    c = x.get("complement") or {}
    art = x["article"] or ("page des CPGE du ministère" if x.get("source") == "esr_cpge" else "")
    L.append(f"| {v} | {', '.join(x['deuxiemes_annees'])} | {art} | {x['phrase']} | "
             f"{(c.get('phrase', '') + ' (' + c.get('source', '') + ')') if c else ''} | {x.get('option', '')} |")
(out / "01_table_voies.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# 2. Agrégats écartés, lignes « Concours » gardées
L = ["# 2. Agrégats SCEI écartés (9 pages 2026) et lignes gardées dont le libellé commence par « Concours »", "", entete,
     "Règle (retouche du 21/11) : la 1re cellule de la ligne porte la classe `tdAvecBarreNoireEnBas` de la page (ligne de "
     "total d'un concours), jamais le libellé. Contrôle, autre signal : le gras. Places étoilées : « * ». À relire "
     "contre les pages `data/raw/prepas/scei2026/<filière>.html` (hors git ; copie dans "
     "`~/projets/_orientai-ref/apres-prepa-lot-a-2026-11-21/sources/scei2026/`).", ""]
for f, x in S.items():
    L += [f"## {f} : {len(x['agregats_ecartes'])} écartés", "", "| Banque | Libellé | Intégrés | Places |", "|---|---|---|---|"]
    L += [f"| {a['banque']} | {a['ecole']} | {'' if a['integres'] is None else a['integres']} | "
          f"{a['places'] or ((str(a['places_communes']) + '*') if a.get('places_communes') else '')} |"
          for a in x["agregats_ecartes"]]
    gardes = [(b["banque"], e["ecole"]) for b in x["banques"] for e in b["ecoles"]
              if e["gras"] or e["ecole"].lower().startswith(("concours", "banque", "total"))]
    L += ["", f"Lignes gardées en gras, ou dont le libellé commence par concours, banque ou total, sans tenir compte de la "
              f"casse : {len(gardes)}"] + [f"- {b} : {e}" for b, e in gardes] + [""]
(out / "02_agregats.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# 3. Lignes école et places : tirage par filière neuve, libellés nouveaux de MP, MPI, PSI, totaux par banque
L = ["# 3. Lignes école et places SCEI 2026", "", entete,
     "« places » : places offertes aux candidats de la 2e année de la page ; « communes » : ligne étoilée de SCEI "
     "(interfilière), places partagées avec d'autres 2e années. Une ligne sans place n'a ni l'un ni l'autre.", ""]
rng = random.Random(GRAINES[0])
for f in NEUVES:
    lignes = [(b["banque"], e) for b in S[f]["banques"] for e in b["ecoles"]]
    tir = sorted(rng.sample(range(len(lignes)), min(30, len(lignes))))
    L += [f"## {f} : tirage de {len(tir)} lignes sur {len(lignes)} (graine {GRAINES[0]})", "",
          "| # | Banque | Concours (total du bloc) | École | Intégrés | Places | Partagées |", "|---|---|---|---|---|---|---|"]
    L += [f"| {i} | {lignes[i][0]} | {lignes[i][1]['concours'] or '(concours propre)'} | {lignes[i][1]['ecole']} | "
          f"{'' if lignes[i][1]['integres'] is None else lignes[i][1]['integres']} | "
          f"{lignes[i][1]['places'] or ''} | {lignes[i][1]['places_communes'] or ''} |" for i in tir] + [""]
anciens = {}
for f in ("MP", "MPI", "PSI"):
    p = cp._Table()
    p.feed(open(f"{d25}/{f.lower()}.html", encoding="utf-8", errors="replace").read())
    anciens[f] = {(b, r[0]) for b, r, a in p.lignes if "data-eco_cod" in a and len(r) >= 17}
nouveaux = [(f, b["banque"], e) for f in ("MP", "MPI", "PSI") for b in S[f]["banques"] for e in b["ecoles"]
            if (b["banque"], e["ecole"]) not in anciens[f]]
L += [f"## MP, MPI, PSI : {len(nouveaux)} lignes dont le couple (banque, libellé) n'existait pas en 2025", "",
      "| 2e année | Banque | Concours (total du bloc) | École | Intégrés | Places | Partagées |", "|---|---|---|---|---|---|---|"]
L += [f"| {f} | {b} | {e['concours'] or '(concours propre)'} | {e['ecole']} | {'' if e['integres'] is None else e['integres']} | "
      f"{e['places'] or ''} | {e['places_communes'] or ''} |" for f, b, e in nouveaux] + [""]
L += ["## Totaux par banque, 9 filières (places propres à la 2e année ; lignes à places communes comptées à part)", "",
      "| 2e année | Banque | Lignes | Places (somme des lignes non étoilées) | Lignes à places partagées | Écoles à concours propre | Concours communs (places du total) |",
      "|---|---|---|---|---|---|---|"]
L += [f"| {f} | {b['banque']} | {len(b['ecoles'])} | {b['places_filiere']} | {b['lignes_places_communes']} | "
      f"{b['ecoles_concours_propre']} | " + " ; ".join(f"{c['nom']} ({c['places'] or (str(c['places_communes']) + ' partagées') if (c['places'] or c['places_communes']) else ''})" for c in b["concours"]) + " |"
      for f, x in S.items() for b in x["banques"]] + [""]
(out / "03_lignes_et_places.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# 3 bis. Une banque complète par filière neuve, telle que l'élève la lit (arbitrage 4 de Jarvis)
L = ["# 3 bis. Une banque complète par filière neuve, sortie de `suites` telle que Claire la reçoit", "", entete,
     "Banque choisie : celle qui a le plus de lignes d'école dans la filière (règle, pas un choix à la main).", ""]
for f in NEUVES:
    b = max(S[f]["banques"], key=lambda x: (len(x["ecoles"]), x["banque"]))
    L += [f"## {f}, « {b['banque']} » ({len(b['ecoles'])} lignes)", "", "```", suites(mention=f, concours=b["banque"]),
          "```", ""]
L += ["# Vues ajoutées (contre-relecture du 21/11, point 2) : regroupements à plusieurs totaux de concours, et renvoi", ""]
for titre, a in (("BCPST, regroupement « ENS »", {"mention": "BCPST", "concours": "ENS"}),
                 ("MP, regroupement « Banque CENTRALE-SUPELEC »", {"mention": "MP", "concours": "Banque CENTRALE-SUPELEC"}),
                 ("MPSI avec « Concours POLYTECH » (trois 2e années : le renvoi joue pour la PSI)",
                  {"mention": "MPSI", "concours": "Concours POLYTECH"}),
                 ("MPI, regroupement « Banque ECOLE POLYTECHNIQUE - interENS » (les deux « ENS de Lyon »)",
                  {"mention": "MPI", "concours": "Banque ECOLE POLYTECHNIQUE - interENS"})):
    L += [f"## {titre}", "", "```", suites(**a), "```", ""]
(out / "03bis_banque_complete.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# 4. Commerce
c = o._commerce_prepa()
L = ["# 4. Prépas de commerce : les 23 programmes, leurs places et la fiche citée", "", entete,
     "À relire contre `data/reference/v3b_places_2026.csv` (ligne `n` du document du ministère des places 2026) et "
     "les fiches citées (`lire_fiche`). Colonne « fiches L3 » : fiches d'entrée après prépa qui portent la ligne `n`.", "",
     "| Banque | n | Programme (nœud) | Places du nœud | Fiches L3 | Lignes « prépa » de la banque portées par ces fiches |",
     "|---|---|---|---|---|---|"]
for cid in pp.BANQUES_COMMERCE:
    for p in c["noeuds"][cid]["ecoles"]:
        fl = pp.lignes_de_fiches(c, cid, p["n"])
        L.append(f"| {cid} | {p['n']} | {p['ecole_programme']} | {p['places']} | {', '.join(c['par_n'].get(p['n'], [])) or '(aucune)'} | "
                 + " ; ".join(f"{x['libelle']} {x['nombre']}" for x in fl) + " |")
L += ["", f"Désaccords nœud/fiches (contrôle) : {pp.desaccords_noeud_fiches(c)}", "",
      "Phrase du ministère citée (page des CPGE, l. 19) :", "", f"> {pp.CHAINE['ministere']['commerce_prepare_aux']}", ""]
(out / "04_commerce.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# 5 et 6. Ce que Claire reçoit, par voie, 2 graines ; voies hors lot
L5 = ["# 5. Voies hors lot : la phrase « pas encore le détail » (aucun détail promis)", "", entete]
L6 = ["# 6. Ce que Claire reçoit de `suites`, par voie : 2 fiches tirées (2 graines) et la voie nommée", "", entete]
voies = list(pp.CHAINE["arrete"]["voies"]) + ["ECG", "ECT"]
hors = {"D1": "ENS Rennes D1", "D2": "ENS Cachan D2", "Lettres": "Lettres", "B/L": "B/L - Lettres et sciences sociales",
        "Chartes": "Ecole nationale des Chartes", "Saint-Cyr": "Option lettres et sciences humaines (St Cyr)"}
for v in voies + list(hors):
    fil = hors.get(v, v)
    fids = [r[0] for r in con.execute("SELECT id FROM formation WHERE type = 'cpge' AND (filiere = ? OR filiere LIKE ?) "
                                      "ORDER BY id", (fil, f"{fil} - %"))]
    if not fids:
        raise SystemExit(f"aucune fiche pour {v}")
    tires = [random.Random(g).choice(fids) for g in GRAINES]
    bloc = [f"## {v} ({len(fids)} fiches) : {tires[0]} (graine {GRAINES[0]}), {tires[1]} (graine {GRAINES[1]})", ""]
    for fid in tires:
        bloc += [f"### suites, id {fid}", "", "```", suites(id=fid), "```", ""]
    if v in voies:
        bloc += [f"### suites, mention « {v} »", "", "```", suites(mention=v), "```", ""]
    (L5 if v in hors else L6).extend(bloc)
(out / "05_hors_lot.md").write_text("\n".join(L5) + "\n", encoding="utf-8")
(out / "06_sorties_par_voie.md").write_text("\n".join(L6) + "\n", encoding="utf-8")
print({p.name: p.stat().st_size for p in sorted(out.iterdir())})
print("lignes nouvelles MP/MPI/PSI :", len(nouveaux), Counter(f for f, _, _ in nouveaux))
