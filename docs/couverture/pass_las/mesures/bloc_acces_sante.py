"""Bloc « Accès santé » des fiches publiques Parcoursup des 800 PASS et LAS, hors ligne, aucun modèle.

Lit les pages déjà en cache (`data/raw/pages_publiques/psup/<g_ta_cod>.html`, manifeste à côté) pour chaque fiche de
type `pass` ou `las` de la base passée en argument. Pour chaque page : présence du titre « Accès santé », filières
candidatables (badges), lien « Nombre de places offertes » (id `lien-nombre-places-sante`), lien Onisep, et quelques
marqueurs du texte de présentation de l'établissement (mineure, majeure, oraux, LAS 2, redoublement, rattachement).
Les marqueurs sont des motifs : ils relèvent, ils ne jugent pas (compte minimum, relu à la main sur un échantillon).

    python -I bloc_acces_sante.py <base.sqlite> <dossier pages_publiques> <sortie.json>
"""
import collections, hashlib, html, json, re, sqlite3, sys

base, pages, sortie = sys.argv[1:4]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
fiches = con.execute("SELECT id, type, etablissement, intitule, specialite, filiere FROM formation "
                     "WHERE type IN ('pass','las') ORDER BY id").fetchall()
# Comptes de la remesure du 09/10 (couverture-2026-10-09, details.txt) : un écart arrête la mesure.
comptes = collections.Counter(f[1] for f in fiches)
assert (comptes["pass"], comptes["las"]) == (287, 513), comptes
manifeste = json.load(open(f"{pages}/manifeste.json", encoding="utf-8"))

# Titre en h3 OU en h4 selon le gabarit de la page (mesure du 10/10 : 64 pages portent « Accès santé » en h3, que
# le motif h4 seul ratait ; témoin : pages sans bloc relevé qui contiennent pourtant la chaîne, compté ci-dessous).
TITRE = re.compile(r"<h([34])[^>]*>\s*Accès santé\s*</h\1>(.*?)(?=<h[34]|<div class=\"fr-col)", re.S)
BADGE = re.compile(r'<span class="fr-badge[^"]*">([^<]+)</span>')
LIEN_PLACES = re.compile(r'<a id="lien-nombre-places-sante"[^>]*href="([^"]+)"[^>]*>([^<]*)</a>')
LIEN_ONISEP = re.compile(r'<a id="lien-onisep"[^>]*href="([^"]+)"')
MARQUEURS = {
    "mineure": r"\bmineure",
    "majeure": r"\bmajeure",
    "oral": r"\boraux?\b|épreuves? orales?|second groupe",
    "las2": r"\bL\.?AS ?2\b|deuxième année de licence|L2\b",
    "redoublement": r"redoubl",
    "rattachement": r"rattach|convention|composante santé|UFR (de )?santé|faculté de (santé|médecine)",
    "kine": r"kin[ée]sith",
    "places_chiffre": r"\b\d{2,4} places\b",
    "taux_reussite": r"taux de (réussite|passage|succès)",
}


def texte(fragment):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", fragment, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t).strip()


def presentation(s):
    i = s.find("Présentation de la formation")
    j = s.find("Accès santé", i)
    return texte(s[i:j]) if i >= 0 and j > i else ""


lignes = []
for fid, typ, etab, intitule, spec, fil in fiches:
    cle = fid.split(":")[1]
    chemin = f"{pages}/psup/{cle}.html"
    try:
        brut = open(chemin, "rb").read()
    except FileNotFoundError:
        lignes.append({"id": fid, "type": typ, "page": "absente"})
        continue
    s = brut.decode("utf-8", errors="replace")
    m = TITRE.search(s)
    bloc = m.group(2) if m else ""
    lp = LIEN_PLACES.search(bloc)
    pres = presentation(s)
    man = manifeste.get(f"psup/{cle}.html", {})
    lignes.append({
        "id": fid, "type": typ, "etablissement": etab, "specialite": spec, "filiere": fil,
        "page_sha256": hashlib.sha256(brut).hexdigest(), "releve_le": man.get("releve_le"),
        "manifeste_sha256_egal": man.get("sha256") == hashlib.sha256(brut).hexdigest() if man else None,
        "bloc_acces_sante": bool(m), "chaine_acces_sante": "Accès santé" in s,
        "filieres_candidatables": [b.strip() for b in BADGE.findall(bloc)],
        "lien_places": lp.group(1) if lp else None, "lien_places_libelle": lp.group(2).strip() if lp else None,
        "lien_onisep": (LIEN_ONISEP.search(s) or [None, None])[1],
        "presentation_car": len(pres),
        "marqueurs": {k: bool(re.search(v, pres, re.I)) for k, v in MARQUEURS.items()},
    })

par_type = collections.defaultdict(collections.Counter)
for l in lignes:
    t = l["type"]
    par_type[t]["fiches"] += 1
    if l.get("page") == "absente":
        par_type[t]["page_absente"] += 1
        continue
    par_type[t]["bloc_acces_sante"] += l["bloc_acces_sante"]
    par_type[t]["temoin_chaine_sans_bloc"] += l["chaine_acces_sante"] and not l["bloc_acces_sante"]
    par_type[t]["lien_places"] += bool(l["lien_places"])
    par_type[t]["manifeste_sha_egal"] += bool(l["manifeste_sha256_egal"])
    par_type[t]["presentation_vide"] += l["presentation_car"] == 0
    par_type[t]["filieres:" + "+".join(sorted(l["filieres_candidatables"])) or "filieres:aucune"] += 1
    for k, v in l["marqueurs"].items():
        par_type[t]["marqueur:" + k] += v
domaines_places = collections.Counter(re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", l["lien_places"])
                                      for l in lignes if l.get("lien_places"))
releves = sorted({(l.get("releve_le") or "")[:10] for l in lignes if l.get("releve_le")})
resume = {"par_type": {k: dict(sorted(v.items())) for k, v in par_type.items()},
          "liens_places_distincts": len({l["lien_places"] for l in lignes if l.get("lien_places")}),
          "domaines_liens_places": dict(domaines_places.most_common()), "dates_releve": releves}
json.dump({"resume": resume, "fiches": lignes}, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(resume, ensure_ascii=False, indent=1))
