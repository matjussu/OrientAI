"""Cas limites de la phrase d'insertion (ordre 2026-12-03-1017), comptés sur la base servie, hors ligne, sans modèle.

Lit la ligne InserSup de rang 1 de chaque formation (celle que montrent la fiche du site, `src/api/fiches.py`
`_insertion`, et la première ligne que lit `lire_fiche`), et range chaque formation dans un cas. Imprime un JSON.
    .venv/bin/python docs/verite/m1-phrases/cas_insertion.py [base]"""
import hashlib
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else \
    Path.home() / "projets/clairiere/ref/train-verite-2026-12-01/base/base_etape_c.sqlite"
SEUIL = 20          # SEUIL_DIFFUSION_INSERSUP, src/v2/outils.py
PETIT = 50          # SEUIL_PETIT_EFFECTIF, site src/lib/clairiere/ecole-b.ts


def cas(l) -> str:
    s, p, t = l["effectif_sortants"], l["effectif_poursuivants"], l["taux_emploi_salarie_fr_12m"]
    if t is None:
        if s is not None and s == 0:
            return "tous_poursuivent"
        if s is not None and s < SEUIL:
            return "sous_le_seuil"
        return "taux_absent_autre"
    if p is not None and p == 0:
        return "personne_ne_poursuit"
    if s is not None and s < PETIT:
        return "peu_de_sortants"
    return "courant"


def main():
    con = sqlite3.connect(BASE)
    con.row_factory = sqlite3.Row
    types = dict(con.execute("SELECT id, type FROM formation"))
    etab = dict(con.execute("SELECT id, etablissement FROM formation"))
    rang1 = {r["id"]: dict(r) for r in con.execute(
        "SELECT * FROM insertion_lue WHERE rang = 1 AND dispositif = 'InserSup'")}
    par_cas, par_cas_type, exemples = Counter(), defaultdict(Counter), {}
    autre_majoritaire = Counter()
    for i, l in rang1.items():
        k = cas(l)
        par_cas[k] += 1
        par_cas_type[k][types.get(i)] += 1
        exemples.setdefault(k, {"id": i, "type": types.get(i), "etablissement": l["etablissement"], "diplome": l["diplome"],
                                "promotion": l["promotion"], "sortants": l["effectif_sortants"],
                                "poursuivants": l["effectif_poursuivants"], "taux_12m": l["taux_emploi_salarie_fr_12m"]})
        s, p, t = l["effectif_sortants"], l["effectif_poursuivants"], l["taux_emploi_salarie_fr_12m"]
        if t is not None and s and p is not None and s + p > 0:
            emploi = round(t * s / 100)
            if 100 * (s + p - emploi - p) / (s + p) >= 50:
                autre_majoritaire[types.get(i)] += 1
    # Périmètre : une même ligne portée par plusieurs formations. Clé : `perimetre_json` (code SISE du diplôme, type de
    # diplôme, établissement) avec promotion et source. Une clé par libellé seulement mêlait le BUT « INFORMATIQUE » et
    # le master « INFORMATIQUE » de Lyon 1 (première version de ce script, 03/12).
    porteurs = defaultdict(list)
    for i, l in rang1.items():
        porteurs[(l["perimetre_json"], l["promotion"], l["source_id"])].append(i)
    partagees = Counter()
    sites_differents = Counter()
    for ids in porteurs.values():
        if len(ids) > 1:
            for i in ids:
                partagees[types.get(i)] += 1
            if len({etab.get(i) for i in ids}) > 1:
                for i in ids:
                    sites_differents[types.get(i)] += 1
    sans_ligne = Counter(t for i, t in types.items() if i not in rang1
                         and t in ("licence", "but", "master", "deust", "licence_pro"))
    jeunes = {r[0] for r in con.execute("SELECT id FROM insertion_lue WHERE dispositif = 'InserJeunes'")}
    print(json.dumps({
        "base": str(BASE), "base_sha12": hashlib.sha256(BASE.read_bytes()).hexdigest()[:12],
        "formations_avec_ligne_insersup_rang1": len(rang1),
        "par_cas": dict(par_cas.most_common()),
        "par_cas_et_type": {k: dict(v.most_common()) for k, v in par_cas_type.items()},
        "exemples": exemples,
        "autre_situation_50_pct_ou_plus_par_type": dict(autre_majoritaire.most_common()),
        "ligne_partagee_par_plusieurs_formations_par_type": dict(partagees.most_common()),
        "ligne_partagee_entre_etablissements_ou_sites_differents_par_type": dict(sites_differents.most_common()),
        "masters_avec_ligne_au_grain_de_la_mention_toutes_specialites": sum(
            1 for i in rang1 if types.get(i) == "master"),
        "taux_publie_sortants_sous_30": sum(1 for l in rang1.values() if l["taux_emploi_salarie_fr_12m"] is not None
                                            and l["effectif_sortants"] is not None and l["effectif_sortants"] < 30),
        "taux_publie_poursuivants_sous_10": sum(1 for l in rang1.values() if l["taux_emploi_salarie_fr_12m"] is not None
                                                and l["effectif_poursuivants"] is not None
                                                and l["effectif_poursuivants"] < 10),
        "sans_ligne_insersup_par_type_licence_but_master_deust": dict(sans_ligne.most_common()),
        "formations_avec_ligne_inserjeunes": len(jeunes),
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
