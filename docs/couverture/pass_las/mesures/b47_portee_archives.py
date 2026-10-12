"""B47 (BACKLOG) : portée du défaut de l'extracteur `_EFFECTIF` (verificateur.py, l. 111), qui lit une année placée
après « bacheliers » (« bacheliers 2022 inscrits ») comme un effectif. Sur toutes les réponses archivées (results/**),
on compte les phrases où une année suit « bacheliers » ; parmi elles, celles où le vérificateur ACTUEL lit cette année
comme un effectif ; et parmi les phrases retirées (`phrases_retirees`), celles qui contiennent un tel effectif.

    python -I b47_portee_archives.py <racine_code> > b47_portee_archives.json      (depuis le worktree)
"""
import glob
import json
import re
import sys

sys.path.insert(0, sys.argv[1])
from src.v2 import verificateur as vf      # noqa: E402

ANNEE_APRES_BACHELIERS = re.compile(r"bacheli[eè]re?s?\s+((?:19|20)\d\d)\b", re.IGNORECASE)
CHAMPS = ("reponse_brute", "reponse_rendue", "reponse")
vus, retirees, fichiers = {}, {}, 0
lus = {"reponses": 0, "chaines_toutes_cles_avec_motif": 0}


def phrases(texte: str) -> list[str]:
    return [p for l in texte.splitlines() for p in re.split(r"(?<=[.!?])\s+", l) if p.strip()]


def annee_lue_en_effectif(p: str) -> list[float]:
    annees = {float(m.group(1)) for m in ANNEE_APRES_BACHELIERS.finditer(p)}
    return sorted({c.value for c in vf.chiffres(p) if c.unit == "effectif" and c.value in annees})


def marcher(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in CHAMPS and isinstance(v, str):
                lus["reponses"] += 1
                for p in phrases(v):
                    if ANNEE_APRES_BACHELIERS.search(p):
                        vus.setdefault(p, annee_lue_en_effectif(p))
            elif k == "phrases_retirees" and isinstance(v, list):
                for p in v:
                    if isinstance(p, str) and ANNEE_APRES_BACHELIERS.search(p):
                        retirees.setdefault(p, annee_lue_en_effectif(p))
            else:
                marcher(v)
    elif isinstance(x, list):
        for v in x:
            marcher(v)
    elif isinstance(x, str) and ANNEE_APRES_BACHELIERS.search(x):
        lus["chaines_toutes_cles_avec_motif"] += 1


# Témoin positif : la citation SIES servie par la chaîne (src/v2/sante_chaine.json) DOIT être lue « 2022 effectif ».
TEMOIN = "Pour 100 bacheliers 2022 inscrits en PASS ou en L.AS, 29 ont été admis en un an."
if annee_lue_en_effectif(TEMOIN) != [2022.0]:
    sys.exit("témoin : l'instrument ne voit pas le défaut sur la citation SIES")
for f in sorted(glob.glob("results/**/*.json", recursive=True)):
    try:
        marcher(json.load(open(f, encoding="utf-8")))
        fichiers += 1
    except (json.JSONDecodeError, UnicodeDecodeError):
        pass
json.dump({"code": vf.__file__, "fichiers_lus": fichiers, "temoin": {"phrase": TEMOIN, "lu": [2022.0]}, **lus,
           "phrases_distinctes_annee_apres_bacheliers": len(vus),
           "dont_annee_lue_comme_effectif": sum(bool(v) for v in vus.values()),
           "phrases_retirees_avec_annee_apres_bacheliers": len(retirees),
           "dont_annee_lue_comme_effectif_retirees": sum(bool(v) for v in retirees.values()),
           "liste": [{"phrase": p, "effectif_annee": v} for p, v in sorted(vus.items())],
           "liste_retirees": [{"phrase": p, "effectif_annee": v} for p, v in sorted(retirees.items())]},
          sys.stdout, ensure_ascii=False, indent=1)
