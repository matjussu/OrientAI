"""Ordre 2026-10-13-1117 : témoin d'image des correctifs B74 à B77, joué DANS le conteneur (aucun modèle, aucun réseau).

    python /t/temoin_image.py health        # /health du conteneur contre /attendu/empreintes_attendues.json (9 clés)
    python /t/temoin_image.py correctifs    # M1 à M4 verts dans l'image, et chaque levier ramène l'état de main

Le serveur du conteneur doit tourner (CMD de l'image) ; la base 9b47 est montée en lecture seule à ORIENTIA_BASE_C_PATH.
Code de sortie 0 seulement si tout est vert.
"""
import json
import os
import sys
import urllib.request
from types import SimpleNamespace

CLES = ("ok", "version", "modele", "serveur", "prompt_fichier_sha", "src_v2_sha", "base_sha_fichier", "base_empreinte",
        "corpus_sha")


def health() -> bool:
    port = os.environ.get("PORT", "8000")
    vu = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=30))["v2"]
    attendu = json.load(open("/attendu/empreintes_attendues.json", encoding="utf-8"))["v2"]
    ecarts = [(k, vu.get(k), attendu.get(k)) for k in CLES if vu.get(k) != attendu.get(k)]
    print(f"/health v2 : {len(CLES) - len(ecarts)} clés égales sur {len(CLES)} ; écarts : {ecarts}")
    return not ecarts


def _executer(o, nom, args):
    r = o.executer(nom, args)
    return r, set(r.ids or [])


def correctifs() -> bool:
    sys.path.insert(0, "/app")
    from src.v2.outils import Outils, Resultat
    from src.v2 import pipeline as pl
    o = Outils(chemin_base=os.environ["ORIENTIA_BASE_C_PATH"], conversation=True, fil=True)
    o.activer_metiers(v06=True)
    pres = json.dumps({"commune": "Toulouse", "rayon_km": 50})
    cas = {
        "M2 MIASHS 59": lambda: {"psup:7044", "psup:7089"} <= _executer(
            o, "chercher_formations", {"departements": ["59"], "intitule_contient": "MIASHS"})[1],
        "M2 STAPS Toulouse": lambda: {"psup:48327", "psup:27531"} <= _executer(
            o, "chercher_formations", {"intitule_contient": "STAPS", "pres_de": pres, "types": ["licence"]})[1],
        "M3 Clermont": lambda: "Clermont-Ferrand" in _executer(o, "trouver_commune", {"nom": "Clermont"})[0].texte,
        "M3 Saint-Denis de La Réunion": lambda: "psup:11879" in _executer(
            o, "trouver_formation", {"commune": "Saint-Denis de La Réunion", "texte": "Leconte de Lisle"})[1],
        "M4 coût ISRP": lambda: "11780 euros" in _executer(o, "comparer", {"ids": ["psup:26071", "psup:26280"]})[0].texte,
    }

    def m1() -> bool:
        def msg(texte="", appels=()):
            calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
                     for i, (n, a) in enumerate(appels)]
            return SimpleNamespace(model=pl.MODELE, choices=[SimpleNamespace(
                message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])

        class Modele:
            def __init__(self, r):
                self.r, self.chat = list(r), self

            def complete(self, **kw):
                return self.r.pop(0)

        class Faux:
            index: list = []

            def __init__(self):
                self.executes = []

            def executer(self, nom, a, etat=None):
                self.executes.append(nom)
                return Resultat(texte="profil" if nom == "mettre_a_jour_profil" else "[psup:1] fiche", ids=[])

        class Filtre:
            def classify(self, m, history=None):
                return SimpleNamespace(label="in_scope", via="t", reason="t", pre_written_response=None)

        appels = [("mettre_a_jour_profil", {"commune": "Lyon"})] + [("lire_fiche", {"id": f"psup:{i}"}) for i in range(7)]
        f = Faux()
        p = pl.Pipeline(Modele([msg(appels=appels)] + [msg("Réponse.")] * 3), outils=f, classifieur=Filtre(),
                        sommeil=lambda s: None)
        p.repondre("q", pl.EtatConversation())
        return f.executes.count("lire_fiche") == pl.PLAFOND_OUTILS

    cas["M1 profil gratuit"] = m1
    leviers = {"M1 profil gratuit": "plafond_compte_tout", "M2 MIASHS 59": "sigles_base_ignores",
               "M3 Clermont": "commune_stricte", "M4 coût ISRP": "comparer_sans_cout"}
    ok = True
    for nom, f in cas.items():
        vert = f()
        ok &= vert
        print(f"{nom} : {'VERT' if vert else 'ROUGE'}")
    for nom, levier in leviers.items():
        os.environ["ORIENTIA_SABOTAGE_V2"] = levier
        rougit = not cas[nom]()
        os.environ.pop("ORIENTIA_SABOTAGE_V2")
        ok &= rougit
        print(f"levier {levier} sur {nom} : {'rougit' if rougit else 'NE ROUGIT PAS'}")
    return ok


if __name__ == "__main__":
    sys.exit(0 if {"health": health, "correctifs": correctifs}[sys.argv[1]]() else 1)
