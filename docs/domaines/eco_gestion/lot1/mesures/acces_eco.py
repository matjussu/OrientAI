"""Test d'accès METHODE.md (règle 1) du lot 1 éco-gestion (ordre 2026-10-22-1450), hors ligne, aucun modèle.

Pour chaque (type, formulation, outil, arguments) : la sortie entière et le nombre de fiches rendues du type visé. Les
ids témoins sont tirés de la base par requête (le plus petit id de la catégorie), jamais tapés (règle 13 iii). Activation
des outils : celle de la v2l servie (conversation, fil, métiers v0.6, lot v2). À lancer sous `unshare -rn`.

    python -I acces_eco.py <racine_code> <base.sqlite> <sortie.json>
"""
import json, re, sqlite3, sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

assert mod.__file__.startswith(racine), mod.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)


def ids(sql, *a):
    return {r[0] for r in con.execute(sql, a)}


def premier(sql, *a):
    """Le plus petit id de la catégorie ; None sur une base qui ne l'a pas (mesure « avant », base de prod)."""
    r = con.execute(sql + " ORDER BY id LIMIT 1", a).fetchone()
    return r[0] if r else None


CAT = {
    "licence éco": ids("SELECT id FROM formation WHERE domaine_regle IN ('E01','E02','E03') AND type='licence'"),
    "BUT": ids("SELECT id FROM formation WHERE domaine_regle='E04'"),
    "CPGE éco": ids("SELECT id FROM formation WHERE domaine_regle='E05'"),
    "école": ids("SELECT id FROM formation WHERE domaine_regle='E06'"),
    "DCG": ids("SELECT id FROM formation WHERE domaine_regle='E07'"),
    "Dauphine": ids("SELECT id FROM formation WHERE domaine_regle='E08'"),
    "prépa éco": ids("SELECT id FROM formation WHERE domaine_regle='E09'"),
    "master éco": ids("SELECT id FROM formation WHERE type='master' AND domaine='eco_gestion'"),
    "PCSI": ids("SELECT id FROM formation WHERE type = 'cpge' AND filiere = 'PCSI'"),
    # « AES » nu désigne aussi bien la licence que le master de cette mention.
    "AES": ids("SELECT id FROM formation WHERE filiere IN ('Administration économique et sociale', "
               "'ADMINISTRATION ECONOMIQUE ET SOCIALE')"),
}
T = {  # témoins, un par catégorie, tirés de la base
    "lic_eco": premier("SELECT id FROM formation WHERE domaine_regle='E02' AND filiere='Economie' AND espace='psup'"),
    "lic_gestion": premier("SELECT id FROM formation WHERE domaine_regle='E02' AND filiere='Gestion' AND espace='psup'"),
    "lic_aes": premier("SELECT id FROM formation WHERE domaine_regle='E03'"),
    "but_gea": premier("SELECT id FROM formation WHERE domaine_regle='E04' AND filiere LIKE 'Gestion des entreprises%'"),
    "but_tc": premier("SELECT id FROM formation WHERE domaine_regle='E04' AND filiere LIKE 'Techniques de comm%'"),
    "ecg": premier("SELECT id FROM formation WHERE domaine_regle='E05' AND filiere LIKE 'ECG%'"),
    "ect": premier("SELECT id FROM formation WHERE domaine_regle='E05' AND filiere LIKE 'ECT%'"),
    "ecole": premier("SELECT id FROM formation WHERE domaine_regle='E06' AND espace='psup'"),
    "dcg": premier("SELECT id FROM formation WHERE domaine_regle='E07' AND espace='psup'"),
    "dauphine": premier("SELECT id FROM formation WHERE domaine_regle='E08'"),
    "master_cca": premier("SELECT id FROM formation WHERE type='master' AND filiere LIKE 'COMPTABILIT%'"),
    "master_mbfa": premier("SELECT id FROM formation WHERE type='master' AND filiere='MONNAIE, BANQUE, FINANCE, ASSURANCE'"),
}

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
o.activer_lot_v2()
if hasattr(o, "activer_perimetre"):      # v2n ; le code de main (mesure « avant ») ne l'a pas
    o.activer_perimetre()

C = []
def cas(typ, form, outil, args, vise):
    C.append((typ, form, outil, args, vise))

# Licences
for nom, sigle, mention, t in (("licence d'économie", "licence éco", "Économie", "lic_eco"),
                               ("licence de gestion", "licence gestion", "Gestion", "lic_gestion"),
                               ("licence administration économique et sociale", "AES", "Administration économique et sociale", "lic_aes")):
    cas(nom, "nom complet", "chercher_formations", {"intitule_contient": nom.replace("licence d'", "").replace("licence de ", "").replace("licence ", "")}, "licence éco")
    cas(nom, "type + domaine", "chercher_formations", {"types": ["licence"], "domaines": ["eco_gestion"]}, "licence éco")
    cas(nom, "sigle", "trouver_formation", {"texte": sigle}, "licence éco" if sigle != "AES" else "AES")
    if sigle == "AES":
        cas(nom, "« licence AES »", "trouver_formation", {"texte": "licence AES"}, "licence éco")
    cas(nom, "nom complet", "trouver_formation", {"texte": nom}, "licence éco")
    cas(nom, "« c'est quoi » (fiche)", "lire_fiche", {"id": T[t], "detail": True}, "licence éco")
    cas(nom, "« ça mène où » (mention)", "metiers", {"mention": f"licence {mention}"}, None)
    cas(nom, "« ça mène où » (fiche)", "metiers", {"id": T[t]}, None)
    cas(nom, "« et après » (suites)", "suites", {"mention": mention}, None)
# BUT
for nom, sigle, t in (("BUT gestion des entreprises et des administrations", "BUT GEA", "but_gea"),
                      ("BUT techniques de commercialisation", "BUT TC", "but_tc"),
                      ("BUT gestion administrative et commerciale des organisations", "BUT GACO", None)):
    cas(nom, "nom complet", "chercher_formations", {"types": ["but"], "intitule_contient": nom[4:]}, "BUT")
    cas(nom, "sigle", "chercher_formations", {"types": ["but"], "intitule_contient": sigle[4:]}, "BUT")
    cas(nom, "sigle", "trouver_formation", {"texte": sigle}, "BUT")
    cas(nom, "nom complet", "trouver_formation", {"texte": nom}, "BUT")
    cas(nom, "« ça mène où » (mention)", "metiers", {"mention": nom}, None)
    if t:
        cas(nom, "« c'est quoi » (fiche)", "lire_fiche", {"id": T[t], "detail": True}, "BUT")
        cas(nom, "« ça mène où » (fiche)", "metiers", {"id": T[t]}, None)
# Prépas
for nom, sigle, t in (("classe préparatoire économique et commerciale ECG", "prépa ECG", "ecg"),
                      ("prépa économique et commerciale voie technologique", "prépa ECT", "ect"),
                      ("prépa ENS D2 économie gestion", "prépa D2", None)):
    cas(nom, "sigle", "chercher_formations", {"intitule_contient": sigle}, "CPGE éco")
    cas(nom, "type cpge + sigle", "chercher_formations", {"types": ["cpge"], "intitule_contient": sigle.split()[-1]}, "CPGE éco")
    cas(nom, "type cpge + domaine", "chercher_formations", {"types": ["cpge"], "domaines": ["eco_gestion"]}, "CPGE éco")
    cas(nom, "sigle", "trouver_formation", {"texte": sigle}, "CPGE éco")
    cas(nom, "nom complet", "trouver_formation", {"texte": nom}, "CPGE éco")
    cas(nom, "« ça mène où » (mention)", "metiers", {"mention": sigle}, None)
    cas(nom, "« et après » (suites)", "suites", {"mention": sigle.split()[-1]}, None)
    if t:
        cas(nom, "« c'est quoi » (fiche)", "lire_fiche", {"id": T[t], "detail": True}, "CPGE éco")
cas("prépa école de commerce", "nom courant", "chercher_formations", {"intitule_contient": "prépa école de commerce"}, "CPGE éco")
cas("prépa école de commerce", "« prépa éco »", "chercher_formations", {"intitule_contient": "prépa éco"}, "CPGE éco")
cas("classe préparatoire économique et commerciale ECG", "« prépa ECG ça mène où » (témoin B118)", "metiers", {"mention": "prépa ECG"}, None)
cas("prépa école de commerce", "nom courant", "trouver_formation", {"texte": "prépa école de commerce"}, "CPGE éco")
# Écoles de commerce
cas("école de commerce", "nom courant", "chercher_formations", {"intitule_contient": "école de commerce"}, "école")
cas("école de commerce", "domaine", "chercher_formations", {"domaines": ["eco_gestion"], "communes": ["Lyon"]}, "école")
cas("école de commerce", "nom courant", "trouver_formation", {"texte": "école de commerce"}, "école")
cas("école de commerce", "« bachelor école de commerce »", "trouver_formation", {"texte": "bachelor école de commerce", "commune": "Paris"}, "école")
cas("école de commerce", "« programme grande école »", "chercher_formations", {"intitule_contient": "grande école"}, "école")
cas("école de commerce", "« c'est quoi » (fiche)", "lire_fiche", {"id": T["ecole"], "detail": True}, "école")
cas("école de commerce", "« ça mène où » (fiche)", "metiers", {"id": T["ecole"]}, None)
# DCG
cas("DCG", "sigle", "chercher_formations", {"intitule_contient": "DCG"}, "DCG")
cas("DCG", "nom complet", "chercher_formations", {"intitule_contient": "diplôme de comptabilité et de gestion"}, "DCG")
cas("DCG", "sigle", "trouver_formation", {"texte": "DCG"}, "DCG")
cas("DCG", "nom complet", "trouver_formation", {"texte": "diplôme de comptabilité et de gestion"}, "DCG")
cas("DCG", "« c'est quoi » (fiche)", "lire_fiche", {"id": T["dcg"], "detail": True}, "DCG")
cas("DCG", "« ça mène où » (mention)", "metiers", {"mention": "DCG"}, None)
cas("DCG", "« ça mène où » (fiche)", "metiers", {"id": T["dcg"]}, None)
cas("DCG", "« expert-comptable » (métier)", "metiers", {"metier": "expert-comptable"}, None)
cas("DCG", "« et après » (DSCG)", "metiers", {"mention": "DSCG"}, None)
# Dauphine
cas("Dauphine", "nom", "chercher_formations", {"intitule_contient": "sciences des organisations"}, "Dauphine")
cas("Dauphine", "établissement", "trouver_formation", {"texte": "Dauphine sciences des organisations"}, "Dauphine")
cas("Dauphine", "« c'est quoi » (fiche)", "lire_fiche", {"id": T["dauphine"], "detail": True}, "Dauphine")
# Masters
for nom, mention, t in (("master finance", "Finance", None), ("master comptabilité contrôle audit", "Comptabilité - contrôle - audit", "master_cca"),
                        ("master monnaie banque finance assurance", "Monnaie, banque, finance, assurance", "master_mbfa"),
                        ("master management", "Management", None)):
    cas(nom, "nom complet", "chercher_masters", {"mention_contient": mention.split(",")[0].split(" -")[0]}, "master éco")
    cas(nom, "domaine", "chercher_masters", {"domaines": ["eco_gestion"], "mention_contient": mention.split(",")[0].split(" -")[0]}, "master éco")
    cas(nom, "nom complet", "trouver_formation", {"texte": nom}, "master éco")
    cas(nom, "« ça mène où » (mention)", "metiers", {"mention": f"master {mention}"}, None)
    if t:
        cas(nom, "« c'est quoi » (fiche)", "lire_fiche", {"id": T[t], "detail": True}, "master éco")
        cas(nom, "« ça mène où » (fiche)", "metiers", {"id": T[t]}, None)
# Revue de Jarvis du 22/10 (B132) : un élève de prépa PCSI ; les prépas scientifiques sont en base par les maths.
for outil, args in (("chercher_formations", {"intitule_contient": "prépa PCSI"}),
                    ("chercher_formations", {"intitule_contient": "prépa physique-chimie"}),
                    ("trouver_formation", {"texte": "PCSI"}), ("metiers", {"mention": "PCSI"}),
                    ("suites", {"mention": "PCSI"})):
    cas("prépa PCSI (témoin B132)", json.dumps(args, ensure_ascii=False), outil, args,
        "PCSI" if outil != "metiers" and outil != "suites" else None)
# Périmètre
cas("droit (hors périmètre)", "« licence de droit »", "chercher_formations", {"intitule_contient": "droit", "types": ["licence"]}, None)
cas("droit (hors périmètre)", "« licence de droit »", "trouver_formation", {"texte": "licence de droit"}, None)
cas("droit (hors périmètre)", "« avocat » (métier)", "metiers", {"metier": "avocat"}, None)

out = []
NON_JOUES = [c for c in C if "id" in c[3] and c[3]["id"] is None]   # témoin absent de cette base (mesure « avant »)
C = [c for c in C if c not in NON_JOUES]
for typ, form, outil, args, vise in C:
    try:
        r = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation())
        t, err = r.texte, None
    except Exception as e:  # noqa: BLE001 - une exception est une sortie du test, pas une panne du test
        t, err = "", f"{type(e).__name__}: {e}"
    rendus = set(re.findall(r"(?:psup|psup_app|mm):[0-9A-Z]+", t))
    out.append({"type": typ, "formulation": form, "outil": outil, "arguments": args, "vise": vise, "erreur": err,
                "fiches_rendues": len(rendus), "du_type_vise": len(rendus & CAT[vise]) if vise else None,
                # Témoin B118 : la chaîne des voies scientifiques donnée à une prépa éco.
                "dit_voies_scientifiques": bool(re.search(r"étoilées|MP\*|X-ENS|Mines-Ponts|voies scientifiques", t)),
                "note_domaine_non_couvert": "que par des formations rattachées à un domaine couvert" in t,
                "pas_encore_relie": "pas encore relié" in t,
                "debut": t[:400], "texte": t})
json.dump({"code": mod.__file__.replace(racine, "<racine>"), "base": base, "temoins": T,
           "categories": {k: len(v) for k, v in CAT.items()}, "cas": out,
           "non_joues": [{"type": c[0], "formulation": c[1], "outil": c[2]} for c in NON_JOUES]},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in CAT.items()}, T)
for x in out:
    print(f"{x['type'][:34]:34} | {x['outil']:19} | {x['formulation'][:26]:26} | rendues={x['fiches_rendues']:3} "
          f"vise={x['du_type_vise']!s:4} | {(x['erreur'] or x['texte'])[:150]!r}")
