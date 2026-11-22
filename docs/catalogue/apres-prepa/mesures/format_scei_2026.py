"""SCEI, statistiques 2026 : publiées ? même format que 2025 ? (ordre 2026-11-18-2030)

Le 08/10, `stat2026/` rendait 401 (sources du lot 7, notes-sources.md, l. 62). Ce script lit chaque page 2026 en
mémoire, la passe au parseur de main (src/collect/prepas.py, _Table), et n'écrit que des COMPTES : rien de la page
n'est enregistré (licence : autorisation de SCEI selon Matteo, texte non lu). Lignes école brutes = lignes portant
data-eco_cod, agrégats compris, à comparer aux « largeurs » de mesure_scei.json (2025).

    python3 -I format_scei_2026.py <racine_code> <sortie.json>
"""
import json, sys, time, urllib.request
from collections import Counter

racine, sortie = sys.argv[1:3]
sys.path.insert(0, racine)
from src.collect import prepas as cp  # noqa: E402

out = {"lu_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "pages": {}}
for fil in ("mp", "mpi", "psi", "pc", "pt", "tsi", "bcpst", "tb", "tpc"):
    url = f"https://www.scei-concours.fr/stat2026/{fil}.html"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            code, texte = r.status, r.read().decode("utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001 - une page absente est un résultat
        out["pages"][fil.upper()] = {"erreur": f"{type(e).__name__}: {e}"}
        continue
    p = cp._Table()
    p.feed(texte)
    ecole = [r for _, r, a in p.lignes if "data-eco_cod" in a]
    entete = Counter(tuple(r) for _, r, a in p.lignes if "data-eco_cod" not in a and r).most_common(2)
    out["pages"][fil.upper()] = {"http": code, "octets": len(texte), "lignes_ecole_brutes": len(ecole),
                                 "largeurs": dict(Counter(len(r) for r in ecole)),
                                 "entete_deux_rangees": [list(t) for t, _ in entete]}
mp25 = json.load(open(__file__.replace("format_scei_2026.py", "mesure_scei.json"), encoding="utf-8"))["MP"]["entete_deux_rangees"]
out["entete_identique_a_2025"] = all(v.get("entete_deux_rangees") == mp25 for v in out["pages"].values())
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out["pages"].items():
    print(k, {a: b for a, b in v.items() if a != "entete_deux_rangees"})
print("en-tête identique à 2025 :", out["entete_identique_a_2025"])
