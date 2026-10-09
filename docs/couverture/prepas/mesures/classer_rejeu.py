"""Classe chaque sortie d'outil changée au rejeu (rejeu_lot.py comparer) par le motif du lot qui la change.

    python3 -I classer_rejeu.py <rejeu_lot_avant_apres.json> > classement.json

Motifs attendus (CONCEPTION-lot-prepas.md, section 6) : B31 (types cupge), A3 (intitulé de prépa), A4 (prépas en
secondaire), lire_fiche d'une prépa, B36 (accès d'un CS ; niveau dans les proches), chaîne d'une prépa (metiers,
suites). Tout autre changement est classé « INATTENDU » et doit être lu."""
import difflib, json, sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
out, compte = [], {}
for outil, x in d["par_outil"].items():
    for c in x["liste"]:
        av, ap = c["avant"] or "", c["apres"] or ""
        plus = [l[1:] for l in difflib.unified_diff(av.splitlines(), ap.splitlines(), lineterm="", n=0)
                if l.startswith("+") and not l.startswith("+++")]
        moins = [l[1:] for l in difflib.unified_diff(av.splitlines(), ap.splitlines(), lineterm="", n=0)
                 if l.startswith("-") and not l.startswith("---")]
        a = c["arguments"]
        texte = "\n".join(plus)
        if outil in ("metiers", "suites") and "Suite d'études :" in ap:
            motif = "chaine_prepa"
        elif "Accès en formation" in texte and all("Accès en formation" in l or "Diplôme :" in l for l in plus):
            motif = "B36_acces_cs"
        elif "niveau de sortie" in texte and outil == "metiers":
            motif = "B36_proches"
        elif outil == "lire_fiche" and "Classe préparatoire : elle ne délivre pas" in texte:
            motif = "lire_fiche_prepa"
        elif outil == "chercher_formations" and "cupge" in json.dumps(a):
            motif = "B31_cupge"
        elif outil == "chercher_formations" and "domaine SECONDAIRE" in texte:
            motif = "A4_secondaire"
        elif outil == "chercher_formations" and "lu_comme" in texte:
            motif = "A3_intitule"
        else:
            motif = "INATTENDU"
        compte[motif] = compte.get(motif, 0) + 1
        out.append({"outil": outil, "arguments": a, "motif": motif, "plus": plus[:6], "moins": moins[:6]})
json.dump({"compte": compte, "detail": out}, sys.stdout, ensure_ascii=False, indent=1)
