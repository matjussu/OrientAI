"""Couverture maths / info / santé (09/10/2026), définition du 07/10, LOGIQUE DE L'OUTIL DE PROD.

Instrument : le code de prod extrait par `git archive 6145f8bf src` (dossier ../code_6145f8bf), importé tel quel.
  M : Outils.metiers(Metiers(id=fiche)) de 6145f8bf, version v2i (activer_fil puis activer_metiers(v06=True), comme
      api/v2.py), meta["nb"] >= 1. Repli direct (mt.depuis_formation) si l'appel lève, compté à part.
  S : définition du 07/10 (commun2.suites_de : masters compatibles d'une mention de licence, étapes etape_lue, natures
      mene_a_* / alimente, depuis les mentions de la fiche et depuis la fiche elle-même). Contrôle croisé « ce que
      l'outil sert » : Outils.suites(Suites(id=fiche)).meta["nb"] > 0, ou une étape rendue par metiers (texte
      « Étape possible » en v0.5 / enregistrement d'étape en v06).
  I : définition du 07/10 : >= 1 ligne de la vue insertion_lue de la fiche avec une colonne taux_* non nulle.
      Contrôle croisé : >= 1 colonne en % de INSERTION_RENDUE (src/eval/format_d.py, ce que lire_fiche rend).
  Pour le témoin, M et S sont AUSSI calculés avec la copie de logique du 07/10 (commun2.atteints / suites_de).

Usage : python -I mesure.py <base.sqlite> <dossier_sortie>   (lecture seule : mode=ro, aucun réseau, aucun modèle)."""
import sys, json, sqlite3, hashlib
from collections import defaultdict, Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
CODE = ICI.parent / "code_6145f8bf"
sys.path.insert(0, str(CODE))
from src.v2 import outils as O            # noqa: E402
from src.v2 import metiers as mt          # noqa: E402
from src.eval.format_d import INSERTION_RENDUE   # noqa: E402

BASE, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
DOMAINES = ("maths", "info", "sante")

# Exigences du 07/10 (c5_definition.py), par type au sens du 07/10 (type_fiche) : inchangées.
TYPES_SUITE = {"licence", "double_licence", "licence_MIASHS", "cpge", "cupge", "pass", "las"}
TYPES_INSERTION = {"licence", "double_licence", "licence_MIASHS", "master", "master_MIASHS", "but", "bts",
                   "ingenieur_cycle"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def type_fiche(tf, intit, tlib, ments):           # copie exacte de commun2.type_fiche (07/10)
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


def categorie(typ, est_cs):
    """Catégories demandées pour la ventilation (09/10). CS : type calculé de prod (TYPES_CALCULES['cs'])."""
    if est_cs:
        return "CS"
    return {"cpge": "CPGE/CUPGE", "cupge": "CPGE/CUPGE", "pass": "PASS", "las": "LAS",
            "licence": "licence", "double_licence": "licence", "licence_MIASHS": "licence",
            "master": "master", "master_MIASHS": "master", "but": "BUT", "bts": "BTS",
            "ifsi": "DE santé", "diplome_sante": "DE santé", "ingenieur_cycle": "école",
            "bachelor_ecole": "bachelor"}.get(typ, "autre")


# --- copie de la logique du 07/10 (commun2.py), pour le témoin seulement ---
def atteints_0710(c, mention):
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
    return d | vm | ve


def suites_0710(c, noeud):
    out = set()
    if noeud.startswith("dn:licence:"):
        out |= {r[0] for r in c.execute("select vers from lien_lu where de=? and nature='compatible_reglementaire'", (noeud,))}
    out |= {r[0] for r in c.execute("select vers from etape_lue where de=?", (noeud,))}
    out |= {r[0] for r in c.execute("select vers from lien_lu where de=? and nature in "
                                    "('mene_a_observe','mene_a_reglementaire','alimente')", (noeud,))}
    return out


def main():
    empreinte = sha(BASE)
    o = O.Outils(chemin_base=BASE, conversation=True, fil=True)      # comme api/v2.py, version v2i
    o.activer_metiers(v06=True)
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    cs_ids = {r[0] for r in c.execute("select f.id from formation f where " + O.bc.TYPES_CALCULES["cs"])}
    cols = [d[0] for d in c.execute("select * from insertion_lue limit 1").description]
    taux = [k for k in cols if k.startswith("taux_")]
    rendus_pct = [col for col, _, u in INSERTION_RENDUE if u == "%"]
    ins = defaultdict(list)
    for row in c.execute("select * from insertion_lue"):
        ins[row[0]].append(dict(zip(cols, row)))
    cache_a, cache_s = {}, {}
    fiches, erreurs = [], Counter()
    for dom in DOMAINES:
        for fid, tf, intit, tlib in c.execute(
                "select r.id, n.type_formation, f.intitule, f.type_libelle from rangement_lu r join noeud n on "
                "n.noeud_id=r.id join formation f on f.id=n.formation_id where r.cle=? and r.role='principal' "
                "order by r.id", (dom,)).fetchall():
            ments = [x[0] for x in c.execute("select vers from lien_lu where de=? and nature='releve_de' "
                                             "and type_vers='diplome_national' order by vers", (fid,))]
            typ = type_fiche(tf, intit, tlib, ments)
            # M, outil de prod
            mode = "outil"
            try:
                r = o.metiers(O.Metiers(id=fid))
                nb, texte, meta = r.meta["nb"], r.texte, r.meta
            except Exception as e:                      # repli : la fonction que l'outil appelle
                erreurs[type(e).__name__ + ": " + str(e)[:80]] += 1
                mode = "direct"
                texte, meta = mt.depuis_formation(o.base.con, o.par_id, fid, None)
                nb = meta["nb"]
            # étapes que metiers rend (une mention avec >= 1 ligne etape_lue n'est pas sautée par depuis_formation)
            etape_rendue = any(c.execute("select 1 from etape_lue where de=? limit 1", (m,)).fetchone() for m in ments)
            try:
                s_outil = o.suites(O.Suites(id=fid)).meta["nb"] > 0
            except Exception as e:
                erreurs["suites " + type(e).__name__ + ": " + str(e)[:60]] += 1
                s_outil = False
            # 07/10
            m0710 = set()
            for m in ments:
                if m not in cache_a:
                    cache_a[m] = atteints_0710(c, m)
                m0710 |= cache_a[m]
            s0710 = set()
            for m in ments + [fid]:
                if m not in cache_s:
                    cache_s[m] = suites_0710(c, m)
                s0710 |= cache_s[m]
            L = ins.get(fid, [])
            i0710 = any(lg.get(k) is not None for lg in L for k in taux)
            i_rendu = any(lg.get(k) is not None for lg in L for k in rendus_pct)
            pred = any(json.loads(lg.get("perimetre_json") or "{}").get("predecesseur") for lg in L)
            fiches.append(dict(id=fid, domaine=dom, type=typ, categorie=categorie(typ, fid in cs_ids),
                               intitule=intit, type_libelle=tlib, mentions=ments, mode_M=mode,
                               M=nb >= 1, nb_metiers=nb, M_0710=len(m0710) >= 1,
                               S=len(s0710) >= 1, S_outil=s_outil or etape_rendue,
                               I=i0710, I_rendu=i_rendu, I_predecesseur=pred,
                               dispositifs=sorted({str(lg.get("dispositif")) for lg in L}),
                               S_exigee=typ in TYPES_SUITE, I_exigee=typ in TYPES_INSERTION))
    res = dict(base=str(BASE), sha256=empreinte, code="6145f8bf (git archive src)", erreurs_outil=dict(erreurs),
               fiches=fiches)
    json.dump(res, open(OUT / "fiches.json", "w"), ensure_ascii=False, indent=0)
    print("base", BASE.name, "sha256", empreinte[:12], "| erreurs outil:", dict(erreurs) or "aucune")


main()
