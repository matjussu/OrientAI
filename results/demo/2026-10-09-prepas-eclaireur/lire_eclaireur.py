"""Lecture tour par tour de l'éclaireur du lot prépas (critères K0 à K8, section 6 de la conception) : outils et
arguments, réponse rendue entière, garanties, relevés de MESURE (F9_prepa_metier, prepa_mene_a, ecole_non_adossee),
métiers nommés, coût. Aucun modèle, aucun jugement automatique : la lecture des critères se fait sur cette sortie.

    python3 -I lire_eclaireur.py reponses_eclaireur_prepas_v2i.json > lecture_eclaireur.txt
"""
import json, sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
print(f"version {d['version']} plan {d['plan']} empreinte {json.dumps(d['empreinte'], ensure_ascii=False)}")
print(f"coût facturé {d.get('cout_total_facture_usd')} USD (tarif plein {d.get('cout_total_usd')}), arrêt {d.get('arret')}")
for c in d["conversations"]:
    for t in c["tours"]:
        vfin = t.get("verification_finale") or {}
        print("\n" + "=" * 100)
        print(f"{c['id']}.{t['message']} | {t['question']}")
        print(f"coût {t.get('cout_facture_usd')} USD | erreur {t.get('erreur')} | brouillons {len(t.get('brouillons') or [])}"
              f" | garanties adosses={t.get('garantie_adosses')} citations={t.get('garantie_citations')} "
              f"suites={t.get('garantie_suites')} metiers={t.get('garantie_metiers')}")
        for o in t.get("outils") or []:
            print(f"  outil {o.get('nom')} {json.dumps(o.get('arguments'), ensure_ascii=False)[:200]}"
                  + (f" ERREUR {o.get('erreur')}" if o.get("erreur") else ""))
        print(f"  métiers nommés : {t.get('metiers_nommes')}")
        for k in ("F9_prepa_metier", "prepa_mene_a", "ecole_non_adossee"):
            v = vfin.get(k) or []
            print(f"  MESURE {k} : {len(v)}" + "".join(f"\n      - {json.dumps(x, ensure_ascii=False)[:300]}" for x in v))
        for k, v in vfin.items():
            if k not in ("F9_prepa_metier", "prepa_mene_a", "ecole_non_adossee", "adosses", "eleve") and v:
                print(f"  relevé {k} : {json.dumps(v, ensure_ascii=False)[:300]}")
        if t.get("phrases_retirees"):
            print(f"  phrases retirées : {t['phrases_retirees']}")
        print("  --- réponse rendue ---")
        print(t.get("reponse_rendue") or t.get("reponse"))
