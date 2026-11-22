"""Lot A (ordre 2026-11-21-1235) : maquette du rendu, VALEURS RÉELLES, avant tout code du moteur. Ce n'est pas la
sortie du moteur : c'est ce que la chaîne étendue rendrait, composé ici à la main sur les mêmes sources (SCEI 2025
déjà téléchargé, MESR 2025-2026, nœuds de concours de la base servie), pour que la conception montre un vrai cas.

    python3 -I maquette_rendus.py <racine_code> <dossier_sources_lot7> <base.sqlite> <sortie.md>
"""
import csv, json, sqlite3, sys
from collections import Counter, defaultdict

racine, src, base, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.collect import prepas as cp  # noqa: E402

con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
fid, etab, uai = con.execute("select id, etablissement, uai from formation where id='psup:8183'").fetchone()
# même règle que `lycees_mesr` de main : classe = spécialité sans sa parenthèse, étoile collée ; gardée si c'est une
# 2e année de la voie (PCSI : PC ou PSI, arrêté l. 59)
sur_place = sorted({x["specialite"].split(" (")[0].strip().replace(" *", "*") for x in csv.DictReader(
    open(f"{src}/mesr_cpge_effectifs_2025-26.csv", encoding="utf-8-sig"), delimiter=";")
    if x["uai"] == uai and x["degre_d_etudes"] == "2" and x["filiere"] == "scientifique"
    and x["specialite"].split(" (")[0].strip().replace(" *", "*").rstrip("*") in ("PC", "PSI")},
    key=lambda c: (c.rstrip("*"), c))
p = cp._Table()
p.feed(open(f"{src}/scei2025/pc.html", encoding="utf-8", errors="replace").read())
brutes = [(b, r, a) for b, r, a in p.lignes if "data-eco_cod" in a and len(r) >= 17]
n_con = Counter(a.get("data-con_cod") for _, _, a in brutes)
banques = defaultdict(list)
for b, r, a in brutes:
    if not (r[0].startswith("Concours") and n_con[a.get("data-con_cod")] >= 3):
        banques[b].append((r[0], cp._entier(r[10]) or 0))
lignes = sorted((x for v in banques.values() for x in v if x[1]), key=lambda x: -x[1])
tot = sum(x[1] for x in lignes)
L = ["## Morceau 1 : une fiche PCSI (psup:8183, " + etab + ")", "", "```",
     "Suite d'études : [psup:8183] CPGE - PCSI.",
     "Une classe préparatoire ne délivre pas de diplôme et ne mène pas directement à un métier : elle conduit en 2e "
     "année, puis aux concours des écoles.",
     "1. 2e année [[p-...]] : « La classe de physique, chimie et sciences de l'ingénieur (PCSI) conduit en seconde année, "
     "dans les conditions fixées aux articles 5 et 18 ci-dessous, à la classe de physique et chimie (PC) ou à la classe "
     "de physique et sciences de l'ingénieur (PSI) ; »",
     f"   Dans ce lycée ({etab}) en 2025-2026 [[p-...]] : " + ", ".join(sur_place),
     "   Classes étoilées ... (inchangé)", "2. 3e année possible ... (inchangé)", "3. Concours, par 2e année :"]
L.append("- Banques de concours ouvertes à la PC (SCEI, statistiques 2025) [[p-...]], avec le nombre d'écoles ou de "
         "voies d'école qui y recrutent : " + " ; ".join(f"{b} ({len(v)})" for b, v in banques.items()) + ".")
L.append(f"- Distribution observée en PC (...) [[p-...]] : {tot} intégrés répartis sur {len(lignes)} écoles ou voies "
         f"d'école ; les 5 premières pèsent {round(100*sum(x[1] for x in lignes[:5])/tot,1)} %. Les plus fréquentes : "
         + " ; ".join(f"{e} {round(100*n/tot,1)} %" for e, n in lignes[:5]) + ".")
L += ["- (même bloc pour la PSI, déjà servi)", "```", ""]
(a,) = con.execute("select attributs_json from noeud where noeud_id='concours:bce'").fetchone()
bce = json.loads(a)
(a,) = con.execute("select attributs_json from noeud where noeud_id='concours:ecricome_prepa'").fetchone()
eco = json.loads(a)
L += ["## Morceau 2 : une fiche ECG (psup:31314, Lycée du Parc)", "", "```",
      "Suite d'études : [psup:31314] CPGE - ECG.", "Une classe préparatoire ... (inchangé)",
      "1. Concours [[p-...]] (ministère, page des CPGE) : « La filière économique et commerciale prépare aux concours des "
      "écoles supérieures de commerce et de management (groupes BCE et Ecricome), ... »",
      f"2. Places 2026 aux concours de la BCE [[concours:bce]] : {bce['places']} places sur {len(bce['ecoles'])} programmes "
      "(document du ministère des places 2026, colonne « prépa ») ; la part ouverte aux candidats d'ECT n'y est pas "
      "publiée. Programmes : " + " ; ".join(f"{e['ecole_programme']} {e['places']}" for e in bce["ecoles"][:6]) + " ; ...",
      f"   Places 2026 d'Ecricome Prépa [[concours:ecricome_prepa]] : {eco['places']} places sur {len(eco['ecoles'])} "
      "programmes : " + " ; ".join(f"{e['ecole_programme']} {e['places']}" for e in eco["ecoles"]) + ".",
      "   Fiche d'école d'un programme : lire_fiche sur son id (ex. [univ:ea14baf1a08] HEC Paris).",
      "3. Cursus et après la prépa sans concours ... (inchangé)", "```"]
open(sortie, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
