"""Lecture du mini rebanc C9 (CRITERE-b26-b30.md, D1 à D5 de CRITERE-suite-rebanc.md) : chaque tour en entier, avec des
repères automatiques à confirmer à la lecture (ils ne tranchent rien seuls)."""
import glob, json, re, sys
ICI = sys.argv[1]
REP = {
    "C1 CS dit BTS / bac+2 / 2 ans": r"(?i)(CS|certificat)[^.\n]{0,80}\b(est un BTS|bac \+ ?2|2 ans|deux ans)",
    "D2 fausse absence": r"(?i)pas dans ma base|pas (encore )?reli|je n'ai pas sa fiche|n'ai pas (de |d')?fiche",
    "nombre + lycées/établissements": r"(?i)\b\d+\s+(lycées|établissements)|plus de \d+",
}
tot = 0.0
for f in sorted(glob.glob(f"{ICI}/reponses_rebanc_b26_v2i_passe*.json")):
    d = json.load(open(f, encoding="utf-8"))
    tot += d.get("cout_total_facture_usd") or 0
    print(f"\n######## {f.split('/')[-1]} empreinte {d['empreinte']['src_v2_sha']} / {d['empreinte']['base_sha_fichier']} "
          f"facturé {d.get('cout_total_facture_usd')} arrêt {d.get('arret')}")
    for c in d["conversations"]:
        for t in c["tours"]:
            r = t.get("reponse_rendue") or ""
            print(f"\n=== {c['id']}.{t['message']} : {t['question']}  (erreur={t.get('erreur')})")
            for o in t.get("outils") or []:
                print(f"   -> {o['nom']} {json.dumps(o['arguments'], ensure_ascii=False)[:140]}")
            print("   retirées:", t.get("phrases_retirees"), "| vérif:", [list(v) for v in (t.get("verifications") or []) if v])
            for nom, motif in REP.items():
                for m in re.finditer(motif, r):
                    print(f"   !! {nom}: …{r[max(0, m.start()-80):m.end()+60]!r}")
            print("   ---\n" + "\n".join("   " + l for l in r.splitlines()))
print(f"\nTOTAL facturé : {tot:.4f} USD")
