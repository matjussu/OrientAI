"""Vérification d'une livraison data/procedures/ (Jarvis, étape 6, contrat sections 2.1 et 3).

Usage : python3 verifie.py <dossier data/procedures> [--sabotage texte|empreinte|licence]
Contrôles : champs requis ; chaque `texte` est mot pour mot dans sa copie ; chaque copie a l'empreinte déclarée ;
chaque source porte une licence de la liste autorisée ; ids uniques et au format <source_id>-NN ; au moins une section
(une preuve sur zéro élément échoue). Témoin positif : --sabotage altère une donnée en mémoire, le script doit échouer.
"""
import hashlib, json, re, sys
from pathlib import Path
LICENCES = ("Licence Ouverte", "texte officiel")  # section 2.1 : Etalab 2.0 ou équivalente ; Légifrance, JO, BO

def main():
    d = Path(sys.argv[1]); sab = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--sabotage" else None
    sources = json.load(open(d / "sources.json", encoding="utf-8"))
    sections = [json.loads(l) for l in open(d / "sections.jsonl", encoding="utf-8") if l.strip()]
    if sab == "texte": sections[0]["texte"] = sections[0]["texte"].replace(" ", "  ", 1)
    if sab == "licence": sources[0]["licence"] = "à vérifier"
    err = []
    if not sections or not sources: err.append("livraison vide")
    par = {s["source_id"]: s for s in sources}
    for s in sources:
        c = (d / "copies" / f"{s['source_id']}.txt").read_bytes()
        if sab == "empreinte" and s is sources[0]: c += b" "
        if hashlib.sha256(c).hexdigest() != s["sha256_copie"]: err.append(f"{s['source_id']}: empreinte")
        if not str(s.get("licence", "")).startswith(LICENCES): err.append(f"{s['source_id']}: licence {s.get('licence')!r}")
        for k in ("organisme", "titre_page", "url", "date_releve", "releve_par", "copie"):
            if not s.get(k): err.append(f"{s['source_id']}: champ {k} vide")
    vus = set()
    for x in sections:
        src = par.get(x["source_id"])
        if not src: err.append(f"{x['id']}: source inconnue"); continue
        copie = (d / "copies" / f"{x['source_id']}.txt").read_text(encoding="utf-8")
        if x["texte"] not in copie: err.append(f"{x['id']}: texte absent de sa copie")
        if len(x["texte"]) > 1500: err.append(f"{x['id']}: > 1500 caractères")
        if not re.fullmatch(re.escape(x["source_id"]) + r"-\d\d", x["id"]) or x["id"] in vus: err.append(f"{x['id']}: id")
        vus.add(x["id"])
    print(f"{len(sources)} sources, {len(sections)} sections, {len(err)} erreur(s)")
    for e in err[:30]: print(" ", e)
    sys.exit(1 if err else 0)

if __name__ == "__main__":
    main()
