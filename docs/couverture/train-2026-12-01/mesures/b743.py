"""B743 : quelle session range une liste appelée sans session, et que se passerait-il si elle n'avait pas de places."""
import json, os, sys, sqlite3
base = sys.argv[1]
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "docs/couverture/b722/mesures"))
import banc; banc.BASE = base
from src.base_c import outils as bc
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
print("places publiées par session :", con.execute("SELECT session, COUNT(*) FROM valeur_lue WHERE champ='places' AND statut='disponible' GROUP BY session ORDER BY session").fetchall())
print("sessions déclarées du champ places :", con.execute("SELECT sessions FROM champ WHERE champ='places'").fetchone())
o = banc.construire()
args = {"types": ["licence"], "communes": ["Paris"], "intitule_contient": "LLCER anglais"}       # B732, sans session
r, ids = banc.jouer(o, args, "")
print("sans session : en-tête =", next(l for l in r.texte.split("\n") if l.startswith("Ordre")) [:110])
print("sans session : filtres =", r.texte.split("\n")[0][:80])
r26, _ = banc.jouer(o, {**args, "session": "2026"}, "")
print("session 2026 demandée :", (r26.erreur or r26.texte)[:160].replace("\n", " "))
# Contrefactuel (aucun code changé) : la clé d'ordre si la session de l'appel était 2026.
for s in ("2025", "2026"):
    cles, res = bc.ordre_places(o.base, ids, s)
    rangee = sorted(ids, key=lambda i: cles[i])
    print(f"ordre_places session {s} : sans_chiffre {res['sans_chiffre']}/{len(ids)} ; égal à l'ordre des ids : {rangee == sorted(ids)} ; rang de psup:9272 : {rangee.index('psup:9272') + 1}")
