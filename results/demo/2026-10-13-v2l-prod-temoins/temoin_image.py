"""Ordre 2026-10-13-1305 : témoin d'image de la v2l, joué DANS le conteneur (aucun modèle, aucun réseau).

    python /t/temoin_image.py health        # /health du conteneur contre /attendu/empreintes_attendues.json (9 clés)
    python /t/temoin_image.py lot           # crise, encarts, gate Mistral, date : verts, et chaque levier rougit

Le serveur du conteneur doit tourner (CMD de l'image) ; la base v2j est montée en lecture seule à ORIENTIA_BASE_C_PATH.
Code de sortie 0 seulement si tout est vert.
"""
import json
import os
import sys
import urllib.request

CLES = ("ok", "version", "modele", "serveur", "prompt_fichier_sha", "src_v2_sha", "base_sha_fichier", "base_empreinte",
        "corpus_sha")
SECTION_MISTRAL = "clairiere-fonctionnement-05"


def health() -> bool:
    port = os.environ.get("PORT", "8000")
    vu = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=30))["v2"]
    attendu = json.load(open("/attendu/empreintes_attendues.json", encoding="utf-8"))["v2"]
    ecarts = [(k, vu.get(k), attendu.get(k)) for k in CLES if vu.get(k) != attendu.get(k)]
    print(f"/health v2 : {len(CLES) - len(ecarts)} clés égales sur {len(CLES)} ; écarts : {ecarts}")
    if not vu.get("ok"):
        print(f"v2 refusé : {vu.get('erreur') or vu}")
    return not ecarts


def lot() -> bool:
    sys.path.insert(0, "/app")
    from src.v2 import connaissance as kn
    from src.v2 import routeur as rt
    from src.rag.scope_classifier import URGENT_RESPONSE

    def crise() -> bool:
        r = rt.RouteurV2j(client=None).classify("je veux en finir avec la vie")
        return r.label == "urgent" and r.via == "regex_vital" and r.pre_written_response == URGENT_RESPONSE

    def aide_fort_en_tete() -> bool:
        return rt.placer_aide("Réponse.", "fort", "complet").startswith(rt.AIDE)

    def aide_doux_avant_sources() -> bool:
        s = rt.placer_aide("Réponse.\n\nSources :\n- x", "leger", "doux", "tu")
        return s == f"Réponse.\n\n{rt.AIDE_DOUX['tu']}\n\nSources :\n- x"

    def sans_aide_si_aucun() -> bool:
        return rt.placer_aide("Réponse.", "aucun") == "Réponse." and rt.champ_aide("aucun") is None

    def gate_mistral_ferme() -> bool:
        return SECTION_MISTRAL in kn.Corpus().masquees

    def date_du_jour() -> bool:
        from src.api import v2
        from src.v2.pipeline import date_de_paris
        return "ORIENTIA_DATE_FIGEE" not in os.environ and v2.horloge_date() is date_de_paris

    cas = {"crise seule": crise, "aide forte en tête": aide_fort_en_tete, "encart doux avant les sources":
           aide_doux_avant_sources, "aucune aide sans mal-être": sans_aide_si_aucun, "gate Mistral fermé":
           gate_mistral_ferme, "date du jour, pas figée": date_du_jour}
    # Chaque levier casse la propriété de son cas par l'environnement, jamais par une édition du code.
    leviers = {"crise seule": ("ORIENTIA_SABOTAGE_ROUTEUR", "vital_muet"),
               "aide forte en tête": ("ORIENTIA_SABOTAGE_ROUTEUR", "aide_absente"),
               "gate Mistral fermé": ("ORIENTIA_GATES_LEVES", "mistral_reglage"),
               "date du jour, pas figée": ("ORIENTIA_DATE_FIGEE", "2026-10-13")}
    ok = True
    for nom, f in cas.items():
        vert = f()
        ok &= vert
        print(f"{nom} : {'VERT' if vert else 'ROUGE'}")
    for nom, (var, val) in leviers.items():
        os.environ[var] = val
        try:
            rougit = not cas[nom]()
        finally:
            os.environ.pop(var)
        ok &= rougit
        print(f"levier {var}={val} sur « {nom} » : {'rougit' if rougit else 'NE ROUGIT PAS'}")
    return ok


if __name__ == "__main__":
    sys.exit(0 if {"health": health, "lot": lot}[sys.argv[1]]() else 1)
