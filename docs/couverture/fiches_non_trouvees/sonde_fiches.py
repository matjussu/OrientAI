"""Ordre 2026-10-13-1117, étape 1 (gratuite) : rejeu hors ligne, sur le code de main et la base gelée 9b47dad5f5e5, des
appels archivés des tours « fiche non trouvée » du banc de recette v2i, et des appels refusés par le plafond.
Aucun modèle, aucun réseau. usage :

    python -I docs/couverture/fiches_non_trouvees/sonde_fiches.py <racine_depot> <base.sqlite>

Témoin positif : V-SAN-06.0 (B72, corrigé en prod le 13/10) doit rendre psup:28053 sur main. S'il ne le rend pas, la
sonde est aveugle et le reste ne prouve rien.
"""
import json
import sys

racine, base = sys.argv[1], sys.argv[2]
sys.path.insert(0, racine)
from src.v2.outils import Outils  # noqa: E402

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
FICHES = {}


def appel(tour, role, nom, args, cherche=()):
    r = o.executer(nom, args)
    ids = list(r.ids or [])
    vus = [c for c in cherche if c in ids or c in (r.texte or "")]
    print(f"[{tour}] {role} : {nom} {json.dumps(args, ensure_ascii=False)}")
    print(f"    erreur={r.erreur} ids={ids[:12]}{' ...' if len(ids) > 12 else ''} ({len(ids)})")
    if cherche:
        print(f"    cherchés {list(cherche)} : rendus {vus}")
    return r


def pres(commune, km):
    return json.dumps({"commune": commune, "rayon_km": km})


# Témoin positif (B72)
r = appel("V-SAN-06.0", "rejeu exact (témoin)", "chercher_formations",
          {"intitule_contient": "orthophonie", "pres_de": pres("Montpellier", 150)}, ["psup:28053"])
TEMOIN = "psup:28053" in (r.ids or [])

# INSA Toulouse : absente de la base ? (rejeu des trois appels du tour)
appel("V-INF-04.0", "rejeu exact", "trouver_formation", {"commune": "Toulouse", "texte": "INSA", "types": ["ecole_ingenieur"]})
appel("V-INF-04.0", "rejeu exact", "trouver_formation", {"texte": "INSA Toulouse"})
appel("V-INF-04.1", "rejeu exact", "trouver_formation",
      {"commune": "Toulouse", "texte": "Institut national des sciences appliquées", "types": ["ecole_ingenieur"]})

# Lyon 1 : la fiche était désignée, sa lecture refusée par le plafond
appel("V-INF-06.0", "appel refusé (plafond), rejoué", "lire_fiche", {"id": "psup:8343"}, ["psup:8343"])
appel("V-INF-06.0", "rejeu exact", "chercher_formations", {"communes": ["Villeurbanne"], "domaines": ["info"], "limite": 30,
                                                          "types": ["licence"]}, ["psup:8343"])

# Nantes : masters d'IA, appel refusé
appel("V-INF-07.0", "appel refusé (plafond), rejoué", "chercher_masters",
      {"domaines": ["info"], "mention_contient": "intelligence artificielle", "pres_de": pres("Nantes", 100)})
appel("V-INF-07.0", "témoin de présence", "chercher_masters", {"domaines": ["info"], "pres_de": pres("Nantes", 100)})

# MIASHS par son sigle
appel("V-MAT-03.0", "rejeu exact", "chercher_formations", {"departements": ["59"], "intitule_contient": "MIASHS"},
      ["psup:7044", "psup:7089"])
appel("V-MAT-03.0", "témoin : nom en toutes lettres", "chercher_formations",
      {"departements": ["59"], "intitule_contient": "mathématiques et informatique appliquées"}, ["psup:7044", "psup:7089"])
appel("V-MAT-03.0", "sigle par trouver_formation", "trouver_formation", {"commune": "Lille", "texte": "MIASHS"},
      ["psup:7044", "psup:7089"])

# Leconte de Lisle : commune en toutes lettres
appel("V-MAT-10.0", "rejeu exact", "trouver_formation",
      {"commune": "Saint-Denis de La Réunion", "texte": "Leconte de Lisle", "types": ["cpge"]}, ["psup:11879"])
appel("V-MAT-10.0", "rejeu exact (après trouver_commune)", "trouver_formation",
      {"commune": "Saint-Denis", "texte": "Leconte de Lisle", "types": ["cpge"]}, ["psup:11879"])

# STAPS accès kiné, Toulouse III
appel("V-SAN-05.0", "rejeu exact", "chercher_formations",
      {"intitule_contient": "STAPS", "pres_de": pres("Toulouse", 50), "types": ["licence"]}, ["psup:48327", "psup:27531"])
appel("V-SAN-05.0", "témoin : mot de l'intitulé", "chercher_formations",
      {"intitule_contient": "kiné", "pres_de": pres("Toulouse", 50)}, ["psup:48327"])
appel("V-SAN-05.0", "sigle par trouver_formation", "trouver_formation", {"commune": "Toulouse", "texte": "STAPS kiné"},
      ["psup:48327"])

# ISRP : le coût est-il dans ce que le modèle a lu ?
r = appel("V-SAN-08.0", "rejeu exact", "comparer", {"ids": ["psup:26071", "psup:26280"]}, ["psup:26071"])
print("    coût de l'ISRP (11780 ou 35340) dans le texte rendu par comparer :",
      any(x in (r.texte or "").replace(" ", "").replace(" ", "") for x in ("11780", "35340")))
r = appel("V-SAN-08.0", "lecture détaillée (non appelée)", "lire_fiche", {"id": "psup:26071", "detail": True}, ["psup:26071"])
print("    coût dans lire_fiche detail :", any(x in (r.texte or "").replace(" ", "").replace(" ", "") for x in ("11780", "35340")))

# Lorraine : aucune recherche de formation au tour ; la donnée était-elle à un appel ?
appel("V-SAN-11.0", "appel non fait (témoin de présence)", "chercher_formations", {"types": ["las"], "pres_de": pres("Nancy", 30)},
      ["psup:39383", "psup:43039"])

# Clermont : la commune
r = appel("V-SAN-12.0", "rejeu exact", "trouver_commune", {"nom": "Clermont"})
print("    texte :", (r.texte or "")[:300].replace("\n", " / "))
appel("V-SAN-12.0", "appel non fait (témoin de présence)", "chercher_formations", {"types": ["pass"], "communes": ["Clermont-Ferrand"]},
      ["psup:26626"])

# Bordeaux : kiné, appel refusé ; IFE trouvé, coût lu ?
appel("V-SAN-20.1", "appel refusé (plafond), rejoué", "chercher_formations",
      {"filieres": ["D.E Masseur-kinésithérapeute"], "pres_de": pres("Bordeaux", 50)})
appel("V-SAN-20.1", "rejeu exact (premier appel, en erreur)", "chercher_formations",
      {"filieres": ["Ergothérapie"], "pres_de": pres("Bordeaux", 50)})

print("\nTÉMOIN POSITIF V-SAN-06.0 :", "VERT (psup:28053 rendu sur main)" if TEMOIN else "ROUGE : sonde aveugle")
sys.exit(0 if TEMOIN else 1)
