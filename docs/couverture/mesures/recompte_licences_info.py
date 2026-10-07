"""Mesure de la conception des lots 1 et 2 (ordre 2026-10-07-1611), lecture seule, base c44cb994d85e.
Lit l'état des lieux de Jarvis : ~/projets/_orientai-ref/couverture-2026-10-07/out/c1_out.json (filières des fiches).
    PYTHONPATH=. unshare -rn python docs/couverture/mesures/recompte_licences_info.py"""
import json, sqlite3, collections
from src.collect.graphe_fil_maths import ReferencesFil, id_mention, sans_tiret_final
con = sqlite3.connect("file:data/processed/base_etape_c.sqlite?mode=ro", uri=True)
refs = ReferencesFil.charger()
libelles = {id_mention("licence", p["licence"]) for p in refs.paires}
c1 = json.load(open("/home/matteo_linux/projets/_orientai-ref/couverture-2026-10-07/out/c1_out.json"))
fil = {f["id"]: f["filiere"] for d in c1["fiches"].values() for f in d}
ids = [r[0] for r in con.execute("select id from rangement_lu where role='principal' and cle='info'")]
deja = {de for (de,) in con.execute("select de from lien where nature='releve_de' and vers like 'dn:licence:%'")}
res = collections.Counter(); ex = collections.defaultdict(list); secondes = collections.Counter()
for fid in ids:
    tf = con.execute("select type_formation from noeud where noeud_id=?", (fid,)).fetchone()[0]
    if tf != "licence": continue
    f = fil.get(fid, "?"); n = id_mention("licence", f); d = refs.doubles.get(fid)
    cl = d["classe"] if d else "simple"
    etat = "deja_relie" if fid in deja else ("annexe" if n in libelles else "hors_annexe")
    res[(cl, etat)] += 1; ex[(cl, etat)].append((fid, f))
    if d and cl == "double_licence" and etat != "deja_relie":
        for m in {sans_tiret_final(x) for x in (d["mention_1"], d["mention_2"])} - {""}:
            secondes[(id_mention("licence", m) in libelles, m)] += 1
for k, v in sorted(res.items()): print(k, v, ex[k][:4])
print("secondes mentions des doubles non reliés :", dict(secondes))
print("filières des doubles hors annexe :", collections.Counter(f for _, f in ex[("double_licence", "hors_annexe")]))
