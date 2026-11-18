import re, sys, pathlib
C = pathlib.Path.home() / "projets/_orientai-ref/relecture-prod-2026-11-18-constats"
ids = sys.argv[1:]
for g in sorted(C.glob("G*.md")):
    t = g.read_text()
    for cid in ids:
        if not cid.startswith(g.stem + "-"):
            continue
        # find heading or line starting block containing id
        m = re.search(r"^(#+ .*?\b%s\b.*?)$(.*?)(?=^#+ |\Z)" % re.escape(cid), t, re.S | re.M)
        if m:
            print("=" * 10, cid); print(m.group(1)); print(m.group(2).strip()[:3500]); continue
        # table row?
        for line in t.splitlines():
            if cid in line:
                print("=" * 10, cid, "(ligne)"); print(line[:3500]); break
