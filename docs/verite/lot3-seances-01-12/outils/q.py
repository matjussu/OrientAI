import sqlite3,sys
from pathlib import Path
con=sqlite3.connect(Path.home()/"projets/clairiere/ref/train-verite-2026-12-01/base/base_etape_c.sqlite")
for q in sys.argv[1:]:
    cur=con.execute(q); cols=[c[0] for c in cur.description] if cur.description else []
    print(cols)
    for r in cur.fetchall()[:60]: print(r)
