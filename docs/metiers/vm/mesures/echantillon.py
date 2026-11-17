"""Échantillon relu à la main (graine 20261117) : 40 salaires stratifiés + 20 métiers neufs (formations citées).
Écrit le brut (HTML de la section) à côté de l'extraction, pour une lecture humaine. Lecture seule."""
import html, json, random, re, sys, zipfile, xml.etree.ElementTree as ET
GRAINE = 20261117
ZIP, DETAIL, SORTIE = sys.argv[1], sys.argv[2], sys.argv[3]
z = zipfile.ZipFile(ZIP); (n,) = [x for x in z.namelist() if x.endswith(".xml")]
fiches = {m.findtext("identifiant"): m for m in ET.parse(z.open(n)).getroot().findall("metier")}

def section_salaire(v):
    m = re.search(r"<h5>\s*Salaire du débutant\s*</h5>\s*(.*?)(?=<h5>|<h3>|$)", v or "", re.S)
    return m.group(1) if m else None

def extraire(raw):
    t = re.sub(r"<br\s*/?>", "\n", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return "\n".join(re.sub(r"[ \t ]+", " ", l).strip() for l in t.split("\n") if l.strip())

strates = {"montant": [], "sans_montant": [], "retour_ligne": [], "long": []}
for mid, m in fiches.items():
    raw = section_salaire(m.findtext("vie_professionnelle"))
    if raw is None: continue
    t = extraire(raw)
    k = "retour_ligne" if "<br" in raw else "long" if len(t) > 150 else "montant" if re.search(r"\d\s*(euros|€)", t) else "sans_montant"
    strates[k].append(mid)
rng = random.Random(GRAINE)
quota = {"montant": 16, "sans_montant": 8, "retour_ligne": 8, "long": 8}
tirage = {k: rng.sample(sorted(v), min(quota[k], len(v))) for k, v in strates.items()}
detail = json.load(open(DETAIL))
neufs = sorted(x["met"] for x in detail)
tirage_neufs = rng.sample(neufs, 20)
out = [f"# Échantillon VM, graine {GRAINE}", "", f"Strates (taille) : " + ", ".join(f"{k} {len(v)}" for k, v in strates.items()), ""]
for k, ids in tirage.items():
    out += [f"## Salaire, strate {k}", ""]
    for mid in ids:
        m = fiches[mid]; raw = section_salaire(m.findtext("vie_professionnelle"))
        out += [f"### {mid} {m.findtext('nom_metier')}", "brut :", "```", raw.strip(), "```", "extrait :", "```", extraire(raw), "```", "verdict : ", ""]
out += ["## Métiers neufs : formations minimales citées", ""]
d = {x["met"]: x for x in detail}
for mid in tirage_neufs:
    m = fiches[mid]
    brut = [(f.findtext("id"), f.findtext("libelle")) for f in m.findall("formations_min_requise/formation_min_requise")]
    out += [f"### {mid} {m.findtext('nom_metier')} (niveau {m.findtext('niveau_acces_min/libelle')}, classe {d[mid]['cat']})",
            f"brut : {brut}", "verdict : ", ""]
open(SORTIE, "w").write("\n".join(out))
print({k: len(v) for k, v in tirage.items()}, len(tirage_neufs))
