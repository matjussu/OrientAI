"""Témoin d'image du lot insertion, joué DANS le conteneur (réseau coupé).
mode health   : /health du serveur lancé par le CMD de l'image, comparé aux empreintes attendues de la branche.
mode chaines  : lire_fiche par le service construit comme en prod (demarrer()) ; si demarrer() refuse, par Outils
                direct sur la même base (sert au contrôle : les chaînes doivent DISPARAÎTRE sur la base de prod)."""
import json, sys, urllib.request

ATTENDU = json.load(open("/attendu/empreintes_attendues.json"))["v2"]
CHAINES = [
    ("psup:10062", "K1", "prédécesseur du BTS biologie médicale"),
    ("psup_app:29486", "K2", "apprentis de ce CFA"),
    ("psup:7467", "K3+D-4", "Emploi salarié en France à 12 mois, chiffre national (toutes les formations de cette mention en France) : 58,73"),
    ("mm:1702076H8SKV", "D-1", "InserSup ne publie pas cette mention de master pour cet établissement"),
]

def health():
    h = json.load(urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=30))
    v2 = h.get("v2") or {}
    print("health.ok", h.get("ok"), "v2.ok", v2.get("ok"))
    if v2.get("ok") is not True:
        print("v2 refusé :", json.dumps(v2, ensure_ascii=False))
        return
    cles = list(ATTENDU)
    ecarts = [(k, ATTENDU[k], v2.get(k)) for k in cles if str(v2.get(k)) != str(ATTENDU[k])]
    print(f"clés comparées : {len(cles)} ; écarts : {len(ecarts)}")
    for k in cles:
        print(f"  {k} = {v2.get(k)}")
    for e in ecarts:
        print("  ÉCART", e)

def chaines():
    from src.api import v2 as service_v2
    try:
        outils = service_v2.demarrer().outils
        print("voie : demarrer() (comme en prod)")
    except Exception as e:
        print("demarrer() refuse :", str(e)[:300])
        from src.v2.outils import Outils
        outils = Outils(chemin_base=service_v2.chemin_base(), conversation=True)
        print("voie : Outils direct (contrôle)")
    for fid, k, chaine in CHAINES:
        r = outils.executer("lire_fiche", {"id": fid})
        print(f"{k:7} {fid:18} présente={chaine in r.texte} erreur={r.erreur}")

{"health": health, "chaines": chaines}[sys.argv[1]]()
