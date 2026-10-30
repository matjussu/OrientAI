"""Témoin de démarrage d'un bras des jeux du chantier vitesse (éclaireurs L2 et L3, banc commun), sans appel au modèle :
la version est construite comme par le lanceur (`charger`, donc `demarrer()`, qui refuse tout autre code, prompt, base ou
corpus que ceux de son ATTENDU), puis on écrit le cerveau qui servira, les empreintes servies, l'échéance de banc, les
leviers de sabotage posés. Rend 0 seulement si tout est conforme à ce qui est exigé ici.
À lancer sous `railway run` (clés de la prod), depuis la racine du bras, avec les variables de `jouer.sh`.
Usage : <python> temoin_demarrage.py <version> <src_v2_sha attendu> <sortie jsonl>
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
version, sha_attendu, sortie = sys.argv[1], sys.argv[2], Path(sys.argv[3])
from src.api import cerveau  # noqa: E402
from src.eval.multiversion.versions import charger  # noqa: E402

v = charger(version)
servie = v.service.empreinte
ligne = {"version": version, "racine": os.getcwd(), "choix": cerveau.choix(),
         "empreinte": {"src_v2_sha": servie.get("src_v2_sha"), "prompt_fichier_sha": servie.get("prompt_fichier_sha"),
                       "base_sha_fichier": servie.get("base_sha_fichier"), "base_empreinte": servie.get("base_empreinte"),
                       "corpus_sha": servie.get("corpus_sha")},
         "base": os.environ.get("ORIENTIA_BASE_C_PATH"), "echeance_banc_s": os.environ.get("ORIENTIA_BANC_ECHEANCE_S"),
         "date_figee": os.environ.get("ORIENTIA_DATE_FIGEE"),
         "sabotages": {k: os.environ[k] for k in os.environ if k.startswith("ORIENTIA_SABOTAGE")}}
attendu = {"src_v2_sha": sha_attendu, "prompt_fichier_sha": "8c50fd5d2442", "base_sha_fichier": "2c614d46a01f", "base_empreinte": "4be6b21b9e9d",
           "corpus_sha": "feb4fb4806ed"}
ecarts = {k: (ligne["empreinte"][k], a) for k, a in attendu.items() if ligne["empreinte"][k] != a}
ligne["ecarts"] = ecarts
with sortie.open("a", encoding="utf-8") as f:
    f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
print(json.dumps(ligne, ensure_ascii=False))
ok = (not ecarts and ligne["choix"]["actif"] == "scaleway" and not ligne["choix"]["anomalie"]
      and not ligne["sabotages"] and ligne["echeance_banc_s"] == "600")
sys.exit(0 if ok else 1)
