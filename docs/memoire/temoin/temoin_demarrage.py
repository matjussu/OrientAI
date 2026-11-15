"""Témoin de démarrage de la v2w, réseau coupé (PROCEDURE-prod-v2w 3.3, ordre 2026-11-14-1900), modelé sur
`docs/verificateur/temoin/temoin_demarrage.py` : `demarrer()`, bloc `v2` de `/health`, bloc `memoire` (`_sante_memoire`
du serveur), et, si `TOUR_OFF=1`, deux tours sans modèle sur le pipeline construit qui disent si une commune déjà
remplie est proposée ou écrite. Le tour passe par ce que la route fait en `off` : `memoire.lire` rend None,
`pour_le_cerveau` le transforme (`src/api/v2.py`, appel de `repondre`), le pipeline ouvre le tour (`Pipeline._ouvrir_memoire`), puis l'outil réel `mettre_a_jour_profil` est appelé comme le modèle
l'appellerait, et le tour se clôt par `memoire.finir_tour` comme dans `src/api/v2.py`. Le modèle n'est pas joué : ce témoin ne dit pas ce que le modèle écrit.

Usage, depuis la racine du dépôt, une fois par cas :
  env ORIENTIA_V2_VERSION=<v2w|v2v> [ORIENTIA_MEMOIRE=...] [ORIENTIA_RELECTURE=...] [TOUR_OFF=1] \
      ORIENTIA_BASE_C_PATH=<base v2t> MISTRAL_API_KEY=factice unshare -rn python docs/memoire/temoin/temoin_demarrage.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from src.api import v2 as sv2

cas = {"ORIENTIA_V2_VERSION": os.environ.get("ORIENTIA_V2_VERSION"), "ORIENTIA_MEMOIRE": os.environ.get("ORIENTIA_MEMOIRE"),
       "ORIENTIA_RELECTURE": os.environ.get("ORIENTIA_RELECTURE")}
try:
    s = sv2.demarrer()
except sv2.V2Indisponible as e:
    print(json.dumps({**cas, "refus": str(e)}, ensure_ascii=False))
    sys.exit(0)
sante = s.sante()
from src.api.server import _sante_memoire
from src.api import memoire as mem
sortie = {**cas, **{k: sante.get(k) for k in ("version", "src_v2_sha", "prompt_fichier_sha", "base_sha_fichier",
                                               "base_empreinte", "corpus_sha")},
          "memoire": _sante_memoire()}
lecture = mem.lire({"profil": {"commune": "Lyon"}}, classe="temoin", avec_billet=True)
sortie["lecture_de_la_route"] = None if lecture is None else type(lecture).__name__
if os.environ.get("TOUR_OFF") == "1":
    from src.v2.pipeline import EtatConversation
    _, p = s.fabriquer()
    etat = EtatConversation()
    tours = []
    for message, commune in (("j'habite à Lyon", "Lyon"), ("en fait j'habite à Nantes", "Nantes")):
        p._ouvrir_memoire(message, etat, mem.pour_le_cerveau(lecture) or {})   # ce que `v2.py` passe à `repondre`
        r = p.outils.executer("mettre_a_jour_profil", {"commune": commune}, etat)
        from src.v2 import memoire as vm
        vm.finir_tour(etat.tour_memoire, etat, f"temoin-{commune}", "")     # comme `src/api/v2.py` après chaque tour servi
        tours.append({"appel": {"commune": commune}, "texte_outil": r.texte[:400], "profil.commune": etat.profil.commune,
                      "propositions": [{k: x.get(k) for k in ("champ", "valeur", "type") if k in x} for x in etat.propositions]})
    sortie["pipeline.memoire"] = p.memoire
    sortie["tours_off"] = tours
print(json.dumps(sortie, ensure_ascii=False, default=str))
