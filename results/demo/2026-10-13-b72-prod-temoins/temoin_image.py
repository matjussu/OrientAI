"""Témoin d'image de B72 (ordre 2026-10-13-0836), joué DANS le conteneur, réseau coupé. Forme reprise de
`../2026-10-12-rendu-prod-temoins/temoin_image.py`.

mode health     : /health du serveur lancé par le CMD de l'image, comparé aux empreintes attendues de la branche
                  (`docs/prod/empreintes_attendues.json`, monté en /attendu).
mode correctifs : le service construit comme en prod (`src.api.v2.demarrer()`), puis ses outils appelés sur les cas de
                  B72, sans levier puis avec chaque levier (`ORIENTIA_SABOTAGE_V2`, posé APRÈS la construction :
                  `demarrer()` refuse de construire le service quand un levier est posé). Sortie 1 si un cas rougit.
"""
import json
import os
import sys
import urllib.request

MONTPELLIER = json.dumps({"commune": "Montpellier", "rayon_km": 150})


def health():
    attendu = json.load(open("/attendu/empreintes_attendues.json"))["v2"]
    h = json.load(urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=30))
    v2 = h.get("v2") or {}
    print("health.ok", h.get("ok"), "v2.ok", v2.get("ok"))
    if v2.get("ok") is not True:
        print("v2 refusé :", json.dumps(v2, ensure_ascii=False))
        return 1
    ecarts = [(k, attendu[k], v2.get(k)) for k in attendu if str(v2.get(k)) != str(attendu[k])]
    print(f"clés comparées : {len(attendu)} ; écarts : {len(ecarts)}")
    for k in attendu:
        print(f"  {k} = {v2.get(k)}")
    for e in ecarts:
        print("  ÉCART", e)
    return 1 if ecarts else 0


def correctifs():
    from src.api import v2 as sv
    s = sv.demarrer()
    o = s.outils
    print("src_v2_sha servi :", s.empreinte["src_v2_sha"])

    def chercher(**a):
        r = o.executer("chercher_formations", a)
        assert r.erreur is None, r.erreur
        return r

    def etat():
        return {"v_san_06": chercher(intitule_contient="orthophonie", pres_de=MONTPELLIER).ids,
                "soins_infirmiers": chercher(intitule_contient="soins infirmiers").meta["nb_resultats"],
                "orthophonie_national_4591": "psup:4591" in chercher(intitule_contient="orthophonie").ids,
                "sondes": {x: chercher(intitule_contient=x).meta["nb_resultats"]
                           for x in ("prévention", "encadrement", "psychologie", "santé")}}
    sans = etat()
    os.environ["ORIENTIA_SABOTAGE_V2"] = "enrichissement_ignore"
    ignore = etat()
    os.environ["ORIENTIA_SABOTAGE_V2"] = "litteral_apres"
    apres = etat()
    del os.environ["ORIENTIA_SABOTAGE_V2"]
    cas = [
        ("V-SAN-06.0 rend psup:28053", "psup:28053" in sans["v_san_06"]),
        ("soins infirmiers : 344", sans["soins_infirmiers"] == 344),
        ("licence psup:4591 rendue (départage littéral)", sans["orthophonie_national_4591"]),
        ("sondes de faux voisins égales à l'état sans les mots", sans["sondes"] == ignore["sondes"]),
        ("levier enrichissement_ignore : V-SAN-06.0 rend psup:4591 seul", ignore["v_san_06"] == ["psup:4591"]),
        ("levier enrichissement_ignore : soins infirmiers 0", ignore["soins_infirmiers"] == 0),
        ("levier litteral_apres : psup:4591 sort", not apres["orthophonie_national_4591"]),
    ]
    print(json.dumps({"sans": sans, "enrichissement_ignore": ignore, "litteral_apres": apres}, ensure_ascii=False))
    for nom, ok in cas:
        print(("VERT  " if ok else "ROUGE ") + nom)
    return 0 if all(ok for _, ok in cas) else 1


if __name__ == "__main__":
    sys.exit({"health": health, "correctifs": correctifs}[sys.argv[1]]())
