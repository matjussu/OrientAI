import re, sys, pathlib
C = pathlib.Path.home() / "projets/_orientai-ref/relecture-prod-2026-11-18-constats"
for cid in sys.argv[1:]:
    t = (C / (cid.split("-")[0] + ".md")).read_text()
    m = re.search(r"^### %s\b.*?(?=^#{2,3} |\Z)" % re.escape(cid), t, re.S | re.M)
    print(m.group(0).strip() if m else f"?? {cid}"); print()
