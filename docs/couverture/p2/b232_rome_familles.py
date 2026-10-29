"""B232, train P2 (ordre 2026-10-28-0840, décision de Jarvis du 28/10) : les 14 grands domaines du ROME 4.0 (France
Travail), familles des métiers dans la sortie de `metiers` d'une licence. Tirés du brut verrouillé (`rome_4_0_v61`,
sha contrôlé par `sources_officielles.chemin_verifie`), jamais tapés ; écrits à plat dans `src/v2` (sous `src_v2_sha`).

    python3 -I docs/couverture/p2/b232_rome_familles.py
"""
import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.collect.sources_officielles import chemin_verifie  # noqa: E402

NOM = "unix_grand_domaine_v461_utf8.csv"


def main() -> int:
    brut = chemin_verifie("rome_4_0_v61")
    with zipfile.ZipFile(brut) as z:
        lignes = list(csv.DictReader(io.StringIO(z.read(NOM).decode("utf-8"))))
    familles = {x["code_grand_domaine"]: x["libelle_grand_domaine"] for x in lignes}
    if len(familles) != 14:
        raise ValueError(f"{len(familles)} grands domaines au lieu de 14")
    sortie = {"_source": "France Travail, ROME 4.0 version 61 (publié le 15/06/2026), fichier " + NOM,
              "_brut_sha256": hashlib.sha256(Path(brut).read_bytes()).hexdigest(),
              "_commande": "python3 -I docs/couverture/p2/b232_rome_familles.py",
              "grands_domaines": familles}
    (RACINE / "src/v2/rome_familles.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                       encoding="utf-8")
    print(len(familles))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
