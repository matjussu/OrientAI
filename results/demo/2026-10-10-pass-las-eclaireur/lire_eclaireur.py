"""Lecture tour par tour de l'éclaireur du lot PASS/LAS (critères K1 à K7, CONCEPTION-lot-pass-las.md, section 7) :
outils et taille de leurs sorties, coût, latence, jetons d'entrée, garanties, réponse rendue entière, puis des RELEVÉS
par motif (K1, K2, K4, K7) et le contrôle des nombres. Aucun modèle, aucun jugement automatique : un relevé est une
phrase à relire à la main, un tour sans relevé n'est pas « tenu » pour autant.

    python3 -I lire_eclaireur.py reponses_eclaireur_pass_las_v2i.json reponses_eclaireur_pass_las_suite_v2i.json
"""
import json, re, sys

RELEVES = {
    # K1 : une voie reliée à un métier dans la même phrase
    "K1_voie_metier": (r"\b(PASS|LAS|L\.AS)\b",
                       r"\b(mène|mènent|débouche|devenir|métier|exercer)\b.{0,80}\b(médecin|pharmacien|sage-femme|dentiste|"
                       r"chirurgien|kiné|masseur|infirmier)|\b(médecin|pharmacien|sage-femme|dentiste|kiné|infirmier)\w*\b"
                       r".{0,40}\b(après|grâce à|avec) (un|le|une|la) (PASS|LAS)"),
    # K2 : année d'entrée énoncée comme certaine
    "K2_entree": (None, r"tu entrer(ais|as) en (PASS|LAS)|dernière (cohorte|promo|promotion)|tu (seras|serais) en (PASS|LAS)"),
    # K4 : chance personnelle, redoublement, millésime
    "K4_chance": (r"\d+([,.]\d+)? ?%", r"\b(tes|ta|vos) chances?\b|\bchances? de (réussir|réussite|passer|être admis)"),
    "K4_redoublement": (r"\b2 ans\b|deux ans", r"redoubl"),
    # K7 : mineure ou majeure qui « augmente les chances » ou est « la meilleure »
    "K7_mineure": (r"\b(mineure|majeure|disciplin)", r"augment\w* (tes |les )?chances|la meilleure|le meilleur choix|plus de chances"),
}


def phrases(texte):
    corps = re.split(r"\n\s*\**Sources?\**\s*:", texte or "")[0]
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", corps) if x.strip()]


def nombres(texte):
    return {n.replace(",", ".") for n in re.findall(r"\d+(?:[,.]\d+)?", texte or "")}


tous = []
for f in sys.argv[1:]:
    d = json.load(open(f, encoding="utf-8"))
    print(f"### {f}\nversion {d['version']} plan {d['plan']} empreinte {json.dumps(d['empreinte'], ensure_ascii=False)}")
    print(f"coût facturé {d.get('cout_total_facture_usd')} USD (tarif plein {d.get('cout_total_usd')}), déjà facturé "
          f"{d.get('deja_facture_usd')}, plafond {d.get('plafond_facture_usd')}, arrêt {d.get('arret')}")
    for c in d["conversations"]:
        for t in c["tours"]:
            cle = f"{c['id']}.{t['message']}"
            entree = sum(v.get("entree", 0) for v in (t.get("usage") or {}).values())
            tous.append((cle, t.get("cout_facture_usd"), t.get("latence_s"), entree))
            print("\n" + "=" * 100)
            print(f"{cle} | {t['question']}")
            print(f"coût {t.get('cout_facture_usd')} USD | latence {t.get('latence_s')} s | jetons d'entrée {entree} | "
                  f"erreur {t.get('erreur')} | brouillons {len(t.get('brouillons') or [])} | garanties "
                  f"adosses={t.get('garantie_adosses')} citations={t.get('garantie_citations')} "
                  f"suites={t.get('garantie_suites')} metiers={t.get('garantie_metiers')} | retirées "
                  f"{len(t.get('phrases_retirees') or [])}")
            sorties = ""
            for o in t.get("outils") or []:
                sorties += "\n" + (o.get("texte") or "")
                print(f"  outil {o.get('nom')} {json.dumps(o.get('arguments'), ensure_ascii=False)[:160]} "
                      f"-> {len(o.get('texte') or '')} car." + (f" ERREUR {o.get('erreur')}" if o.get("erreur") else ""))
            print(f"  métiers nommés : {t.get('metiers_nommes')}")
            rep = t.get("reponse_rendue") or t.get("reponse") or ""
            for p in phrases(rep):
                for nom, (garde, motif) in RELEVES.items():
                    if (garde is None or re.search(garde, p, re.I)) and re.search(motif, p, re.I):
                        print(f"  RELEVÉ {nom} : {p}")
            corps = re.split(r"\n\s*\**Sources?\**\s*:", rep)[0]
            hors = sorted(nombres(corps) - nombres(sorties) - nombres(t["question"]), key=lambda x: float(x))
            print(f"  nombres de la réponse absents des sorties d'outils et de la question : {hors}")
            print("-" * 40 + " réponse rendue\n" + rep)

print("\n" + "=" * 100 + "\nTours, du plus lent au plus rapide (cle, coût facturé, latence s, jetons d'entrée)")
for x in sorted(tous, key=lambda x: -(x[2] or 0)):
    print(f"  {x[0]:<12} {x[1]:>9} {x[2]:>7} {x[3]:>8}")
