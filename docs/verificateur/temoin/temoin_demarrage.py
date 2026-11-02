"""Témoin de démarrage local de la v2v (ordre 2026-11-02-1515), réseau coupé : `demarrer()` puis `/health` (bloc v2) et le
mode reçu par le pipeline. Usage, depuis la racine du dépôt, une fois par cas :
  env ORIENTIA_V2_VERSION=<v2v|v2t> [ORIENTIA_VERIFICATEUR=<mode>] ORIENTIA_BASE_C_PATH=<base v2t> MISTRAL_API_KEY=factice \
      unshare -rn python docs/verificateur/temoin/temoin_demarrage.py
Sortie du 02/11 : demarrage.txt."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from src.api import v2 as sv2
try:
    s = sv2.demarrer()
    sante = s.sante()
    _, p = s.fabriquer()
    print(json.dumps({"ORIENTIA_V2_VERSION": sv2.VERSION, "ORIENTIA_VERIFICATEUR": os.environ.get("ORIENTIA_VERIFICATEUR"),
                      "version": sante["version"], "src_v2_sha": sante["src_v2_sha"], "base": sante["base_sha_fichier"],
                      "cles_fin": list(sante)[-2:], "verificateur": sante["verificateur"],
                      "pipeline.verificateur": p.verificateur,
                      "limite_tour": sante["limite_tour"], "pipeline.echeance_s": p.echeance_s}, ensure_ascii=False))
except sv2.V2Indisponible as e:
    print(json.dumps({"ORIENTIA_V2_VERSION": sv2.VERSION, "refus": str(e)}, ensure_ascii=False))
