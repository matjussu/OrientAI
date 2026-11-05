"""Page côte à côte pour Matteo, autonome (aucune ressource externe). Sortie : ~/projets/_orientai-ref/analyse-large4-2026-11-05/index.html."""
import html, json, re
from pathlib import Path
import charger as ch

OUT = Path.home() / "projets/_orientai-ref/analyse-large4-2026-11-05/index.html"
Q = {q["id"]: q for q in ch.questions()}
S = json.load(open(ch.ICI / "paires_scores.json"))
SEL = json.load(open(ch.ICI / "cote_a_cote.json"))
RES = json.load(open(ch.ICI / "resultats.json"))["principal"]


def rendu(t: str) -> str:
    corps, n = ch.sans_sources(t)
    out, liste = [], False
    for ligne in corps.replace("’", "'").splitlines():
        x = html.escape(ligne.strip())
        x = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", x)
        if x.startswith("- "):
            if not liste:
                out.append("<ul>"); liste = True
            out.append(f"<li>{x[2:]}</li>")
            continue
        if liste:
            out.append("</ul>"); liste = False
        if x:
            out.append(f"<p>{x}</p>")
    if liste:
        out.append("</ul>")
    if n:
        out.append(f'<p class="src">Bloc Sources : {n} références, non reproduit ici.</p>')
    return "\n".join(out)


VERD = {2: "nettement mieux", 1: "mieux"}


def carte(i, phrase, gagnant):
    q = Q[i]
    s = S[i]
    j = " ; ".join(f"{k.upper()} : {'Large 4' if s[k] > 0 else 'GLM'} {VERD[abs(s[k])]}" for k in ("j1", "j2"))
    a, b = q["reponses"][0], q["reponses"][1]
    nom_ref = "GLM 5.3, v2v (Scaleway, 210 s)" if b["bras"] == "ref_prod" else "GLM 5.3, v2t (Mistral, vérificateur actif, 120 s)"
    avant = ""
    if q["tour"] > 0:
        p = Q[f"{q['conversation']}.{q['tour'] - 1}"]
        avant = f'<p class="avant">Message précédent de l\'élève : « {html.escape(p["question"])} »</p>'
    return f"""<article class="paire" id="{i}">
<header><span class="id">{i}</span><span class="banc">{q['banc']}</span><span class="juges">{j}</span></header>
{avant}<p class="q">« {html.escape(q['question'])} »</p>
<p class="diff">{html.escape(phrase)}</p>
<div class="cols">
<details{' open' if gagnant == 'l4' else ''}><summary>Large 4 <span>{a['duree_s']:.0f} s, {len(a['reponse'])} car.</span></summary><div class="rep">{rendu(a['reponse'])}</div></details>
<details{' open' if gagnant == 'glm' else ''}><summary>{nom_ref} <span>{b['duree_s']:.0f} s, {len(b['reponse'])} car.</span></summary><div class="rep">{rendu(b['reponse'])}</div></details>
</div></article>"""


j1, j2 = RES["j1"], RES["j2"]
page = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Large 4 contre GLM</title>
<style>
:root{{--fond:#faf9f6;--carte:#fff;--texte:#1f2328;--doux:#5b616b;--trait:#e3e0d8;--l4:#2f5d8a;--glm:#2e7a4f;--accent:#f1eee6}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--fond:#15171a;--carte:#1d2024;--texte:#e6e4df;--doux:#a3a7ad;--trait:#30343a;--l4:#7fb0e0;--glm:#7cc79b;--accent:#24282d}}}}
:root[data-theme="dark"]{{--fond:#15171a;--carte:#1d2024;--texte:#e6e4df;--doux:#a3a7ad;--trait:#30343a;--l4:#7fb0e0;--glm:#7cc79b;--accent:#24282d}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--fond);color:var(--texte);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px 64px}}h1{{font-size:1.6rem;margin:.2em 0}}h2{{font-size:1.2rem;margin:2.2em 0 .6em;padding-bottom:.3em;border-bottom:2px solid var(--trait)}}
.chapo{{color:var(--doux);max-width:70ch}}.chiffres{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:18px 0}}
.chiffres div{{background:var(--carte);border:1px solid var(--trait);border-radius:10px;padding:12px 14px}}.chiffres b{{display:block;font-size:1.25rem}}
.paire{{background:var(--carte);border:1px solid var(--trait);border-radius:12px;padding:14px 16px;margin:14px 0}}
.paire header{{display:flex;flex-wrap:wrap;gap:8px 14px;font-size:.85rem;color:var(--doux)}}.id{{font-weight:700;color:var(--texte)}}
.q{{font-weight:600;margin:.5em 0}}.avant{{font-size:.9rem;color:var(--doux);margin:.4em 0}}.diff{{background:var(--accent);border-radius:8px;padding:8px 12px;margin:.4em 0 .8em}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}}@media (max-width:760px){{.cols{{grid-template-columns:1fr}}}}
details{{border:1px solid var(--trait);border-radius:8px;padding:6px 10px;min-width:0}}summary{{cursor:pointer;font-weight:600}}summary span{{font-weight:400;color:var(--doux);font-size:.85rem;margin-left:6px}}
details:first-child summary{{color:var(--l4)}}details:last-child summary{{color:var(--glm)}}.rep{{font-size:.93rem;overflow-wrap:anywhere}}.rep ul{{padding-left:1.2em}}.src{{color:var(--doux);font-size:.85rem}}
</style></head><body><main>
<h1>Large 4 contre GLM 5.3 : les réponses côte à côte</h1>
<p class="chapo">Ordre 2026-11-05-1839, 05/11/2026. Banc du 03/11 : Large 4 (high, boucle de la prod, chez Mistral, 210 s) contre la référence déjà jouée. Sur 125 paires, la référence est la v2t (GLM chez Mistral, vérificateur actif, 120 s) pour 111, et la prod v2v (GLM chez Scaleway, 210 s) pour 14. Deux juges à l'aveugle, ordre tiré au sort, 8 témoins réussis sur 8 chacun. Un seul tirage par tour. Le modèle est nommé ici.</p>
<div class="chiffres">
<div><b>GLM fait mieux</b>règle écrite avant les verdicts, tenue chez les deux juges</div>
<div><b>{j1['l4']} contre {j1['glm']}</b>juge 1 : paires gagnées par Large 4 contre GLM, net {j1['net']:+.0f} points [{j1['ic'][0]:+.0f} ; {j1['ic'][1]:+.0f}]</div>
<div><b>{j2['l4']} contre {j2['glm']}</b>juge 2, net {j2['net']:+.0f} points [{j2['ic'][0]:+.0f} ; {j2['ic'][1]:+.0f}]</div>
<div><b>{RES['conc_l4']} contre {RES['conc_glm']}</b>paires où les deux juges sont d'accord</div>
</div>
<h2>Là où Large 4 fait vraiment mieux ({len(SEL['l4'])})</h2>
{''.join(carte(i, p, 'l4') for i, p in SEL['l4'])}
<h2>Là où GLM fait vraiment mieux ({len(SEL['glm'])})</h2>
{''.join(carte(i, p, 'glm') for i, p in SEL['glm'])}
<p class="chapo">Choix des paires : parmi celles où les deux juges donnent le même gagnant, les plus nettes, en évitant les doublons de sujet. Les deux échéances de Large 4 (V-SAN-06.0, E8.0), gagnées par GLM, sont écartées d'ici : elles relèvent du fournisseur, pas du texte. Les liens de sources sont résumés. Détail : branche <code>docs/analyse-large4</code>, dossier <code>docs/un_coup/large4/analyse/</code>.</p>
</main></body></html>"""
OUT.write_text(page)
print(OUT, len(page))
