"""Commun aux scripts « couverture info / santé / maths » (07/10/2026). Copie adaptée de scripts_e/commun.py (audit E) :
même lecture des métiers que l'outil (src/v2/metiers.py, depuis_formation), plus la lecture des SUITES (outil
`suites` de src/v2/outils.py : compatible_reglementaire depuis une mention de licence ; étapes etape_lue). Lecture
seule : base ouverte en mode=ro, aucun réseau. Lancer avec python3 -I."""
import json, re, sqlite3, unicodedata, xml.etree.ElementTree as ET
from collections import defaultdict

S = "/tmp/claude-1000/-home-matteo-linux/5fe2a0ba-f1ba-4969-b2e4-c12ab6bb1261/scratchpad/couverture/"
import os
BASE = os.environ.get("COUV_BASE", "/home/matteo_linux/projets/_orientai-ref/metiers/audit-2026-10-06/base_prod_c44cb994d85e.sqlite")
XML = S + "bruts/onisep/Onisep_Ideo_Fiches_Metiers_15092026.xml"
OUT = os.environ.get("COUV_OUT", S + "out/")
DOMAINES = ("maths", "info", "sante")


def con():
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def norme(t):
    s = unicodedata.normalize("NFKD", t or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))


def onisep():
    r = ET.parse(XML).getroot()
    out = {}
    for m in r.findall("metier"):
        i = m.findtext("identifiant").strip()
        out[i] = dict(
            nom=(m.findtext("nom_metier") or "").strip(),
            niveau=(m.findtext("niveau_acces_min/libelle") or "").strip(),
            romes=sorted({(x.text or "").strip() for x in m.findall("romesV3/romeV3") if (x.text or "").strip()}),
            fors={f.findtext("id").strip(): (f.findtext("libelle") or "").strip()
                  for f in m.findall("formations_min_requise/formation_min_requise")},
            secteurs=[(s.findtext("libelle") or "").strip() for s in m.findall("secteurs_activite/secteur_activite")],
            synonymes=[(s.findtext("nom_metier") or "").strip() for s in m.findall("synonymes/synonyme")],
        )
    return out


def atteints(c, mention):
    """Identique à scripts_e/commun.py (audit E) : directs, via masters compatibles (licence), via étapes."""
    d = {r[0] for r in c.execute("select metier from metier_lu where de=?", (mention,))}
    vm = set()
    if mention.startswith("dn:licence:"):
        for (s,) in c.execute("select vers from lien_lu where de=? and nature='compatible_reglementaire'", (mention,)).fetchall():
            vm |= {r[0] for r in c.execute("select metier from metier_lu where de=?", (s,))}
    ve, vus, pile = set(), set(), [mention]
    while pile:
        x = pile.pop()
        for (v,) in c.execute("select vers from etape_lue where de=?", (x,)).fetchall():
            if v not in vus:
                vus.add(v); pile.append(v)
                ve |= {r[0] for r in c.execute("select metier from metier_lu where de=?", (v,))}
    return {"direct": d, "via_master": vm, "via_etape": ve}


def suites_de(c, noeud):
    """Suites que l'outil peut rendre depuis un noeud : masters compatibles (outil `suites`, licence seulement),
    étapes (etape_lue), et toute nature de poursuite exposée par lien_lu (mene_a_observe, mene_a_reglementaire,
    alimente), au cas où elles existeraient. Rend dict canal -> set(cibles)."""
    out = defaultdict(set)
    if noeud.startswith("dn:licence:"):
        out["master_compatible"] |= {r[0] for r in c.execute(
            "select vers from lien_lu where de=? and nature='compatible_reglementaire'", (noeud,))}
    out["etape"] |= {r[0] for r in c.execute("select vers from etape_lue where de=?", (noeud,))}
    out["mene_a"] |= {r[0] for r in c.execute(
        "select vers from lien_lu where de=? and nature in ('mene_a_observe','mene_a_reglementaire','alimente')", (noeud,))}
    return out


def type_fiche(tf, intit, tlib, ments):
    """Types de l'audit E pour maths (licence / double / MIASHS / master / master MIASHS), étendus : les fiches
    rangées « autre » qui sont des BTS par leur libellé (Cybersécurité = BTS CIEL, Services numériques aux
    organisations = BTS SIO renommé) gardent un type à part pour ne pas être confondues avec les vrais « autre »."""
    typ = tf
    if tf == "licence" and (len(ments) >= 2 or "DOUBLE" in (intit or "").upper()):
        typ = "double_licence"
    elif tf == "licence" and any("SCIENCES HUMAINES ET SOCIALES" in m for m in ments):
        typ = "licence_MIASHS"
    if tf == "master" and any("MIASHS" in m for m in ments):
        typ = "master_MIASHS"
    if tf == "autre" and tlib in ("Cybersécurité", "Services numériques aux organisations",
                                  "Services informatiques aux organisations"):
        typ = "autre_BTS_par_libelle"
    return typ


def fiches_domaine(c, cle, role=None):
    q = """select r.id, r.role, n.type_formation, f.intitule, f.type_libelle, f.filiere, f.espace
           from rangement_lu r join noeud n on n.noeud_id=r.id join formation f on f.id=n.formation_id
           where r.cle=?""" + (" and r.role=?" if role else "") + " order by r.id"
    return c.execute(q, (cle, role) if role else (cle,)).fetchall()


def dump(nom, obj):
    json.dump(obj, open(OUT + nom, "w"), ensure_ascii=False, indent=1,
              default=lambda o: sorted(o) if isinstance(o, set) else str(o))
