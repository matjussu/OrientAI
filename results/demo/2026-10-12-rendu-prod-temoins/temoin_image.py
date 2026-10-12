"""Témoin d'image du lot rendu propre (ordre 2026-10-12-1535), joué DANS le conteneur, réseau coupé.

mode health     : /health du serveur lancé par le CMD de l'image, comparé aux empreintes attendues de la branche
                  (`docs/prod/empreintes_attendues.json`, monté en /attendu).
mode correctifs : le service construit comme en prod (`src.api.v2.demarrer()`, pipeline aux réglages de
                  `fabrique_mistral`, sans client), et 4 tours d'archive rejoués (outils archivés ré-exécutés sur la base
                  montée, `chercher_connaissance` relu dans son texte archivé), un par correctif. Lancé une fois sans
                  levier (attendu : les 4 corrigés) et une fois par levier (`ORIENTIA_SABOTAGE_V2`, attendu : le défaut
                  de SA famille revient, tel que l'archive l'a affiché).
Archives montées en lecture seule en /archives (= results/demo de la branche)."""
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ARCH = Path("/archives")
CITE = re.compile(r"\[\[([A-Za-z0-9][A-Za-z0-9_.-]*)\]\]")


def health():
    attendu = json.load(open("/attendu/empreintes_attendues.json"))["v2"]
    h = json.load(urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=30))
    v2 = h.get("v2") or {}
    print("health.ok", h.get("ok"), "v2.ok", v2.get("ok"))
    if v2.get("ok") is not True:
        print("v2 refusé :", json.dumps(v2, ensure_ascii=False))
        return
    ecarts = [(k, attendu[k], v2.get(k)) for k in attendu if str(v2.get(k)) != str(attendu[k])]
    print(f"clés comparées : {len(attendu)} ; écarts : {len(ecarts)}")
    for k in attendu:
        print(f"  {k} = {v2.get(k)}")
    for e in ecarts:
        print("  ÉCART", e)


def _service():
    from src.api import v2 as sv
    from src.v2.pipeline import Pipeline

    class Filtre:
        def classify(self, *a, **k):
            raise AssertionError("non appelé")
    s = sv.demarrer()
    p = Pipeline(None, outils=s.outils, classifieur=Filtre(), prompt=sv.prompt_version(), connaissance=True,
                 conversation=True, fil=sv.avec_fil(), metiers=sv.avec_metiers(),
                 sources_par_lien=sv.avec_sources_par_lien())
    return s, p


def _executer(outils, o, etat):
    from src.v2.outils import Resultat
    from src.v2.pipeline import noter_resultat
    if o["nom"] == "chercher_connaissance":
        corpus = outils.corpus
        secs = [i for i in dict.fromkeys(CITE.findall(o.get("texte") or "")) if i in corpus.par_id]
        etat.sections.update({i: corpus.par_id[i] for i in secs})
        res = Resultat(texte=o.get("texte") or "", ids=list(o.get("ids_rendus") or []),
                       valeurs=corpus.valeurs([corpus.par_id[i] for i in secs]), erreur=o.get("erreur"))
    else:
        res = outils.executer(o["nom"], json.dumps(o.get("arguments") or {}), etat)
    noter_resultat(o["nom"], res, etat, True, True)


def _fin(p, fichier, conv, rang):
    from src.v2.pipeline import EtatConversation
    d = json.loads((ARCH / fichier).read_text(encoding="utf-8"))
    tours = next(c for c in d["conversations"] if c["id"] == conv)["tours"]
    etat = EtatConversation()
    for t in tours[:rang]:
        etat.messages_eleve.append(t["question"])
        for o in t["outils"]:
            if o.get("execute", True):
                _executer(p.outils, o, etat)
    t = tours[rang - 1]
    trace = {"outils": t["outils"], "latence_s": {}, "brouillons": t["brouillons"]}
    return p._fin(t["question"], t["reponse_brute"], etat, trace, time.time())["reponse"], t["reponse_rendue"]


def correctifs():
    from src.v2.pipeline import phrase_resultat, trouve
    from src.v2.pipeline import EtatConversation
    s, p = _service()
    # `demarrer()` refuse de construire le service quand ORIENTIA_SABOTAGE_V2 est posée (garde de prod, vérifié le
    # 12/10 dans cette image) : le levier est donc posé APRÈS la construction, dans ce seul processus de témoin.
    levier = os.environ.get("TEMOIN_LEVIER") or "aucun"
    if levier != "aucun":
        os.environ["ORIENTIA_SABOTAGE_V2"] = levier
    print("levier :", levier, "; src_v2_sha servi :", s.empreinte["src_v2_sha"])
    cas = [
        ("R1", "nom_efface", "2026-10-08-b16-b17-rebanc/reponses_rebanc_b16b17_v2i_passe3.json", "M2", 1,
         lambda r: "Cannes ( et)." in r),
        ("R2", "separateurs_laisses", "2026-10-10-pass-las-eclaireur/reponses_rebanc_pass_las_v2i_passe1.json", "S9", 1,
         lambda r: "redouble pas,,." in r),
        ("R3", "sources_doublees", "2026-10-08-b26-b30-eclaireur/reponses_rebanc_b26_v2i_passe1.json", "M3", 2,
         lambda r: r.count("\nSources :") > 1),
    ]
    for nom, lev, fichier, conv, rang, defaut in cas:
        rendu, archive = _fin(p, fichier, conv, rang)
        print(f"{nom} {conv}.{rang} : défaut présent={defaut(rendu)} (dans l'archive : {defaut(archive)})")
    r = s.outils.executer("metiers", json.dumps({"metier": "kinésithérapeute"}), EtatConversation())
    etiq = phrase_resultat("metiers", r, trouve("metiers", r))
    print(f"R4 metiers kinésithérapeute : étiquette « {etiq} »")


{"health": health, "correctifs": correctifs}[sys.argv[1]]()
