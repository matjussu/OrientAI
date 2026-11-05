"""Coût par question en EUR sur les tarifs relus par Jarvis dans la console Mistral (05/11, 18h42, zone eu, standard),
mêmes tours et même méthode que cout_vitesse.py (analyse Large 4). Usage : python cout_eur.py <dossier analyse>."""
import sys, statistics as st
sys.path.insert(0, sys.argv[1])
import charger as ch, cout_vitesse as cv
# EUR par million : (entrée, cache, sortie). Scaleway : facture du 02/11 (config.py l.49-52), cache non remisé.
P = {"GLM Scaleway": (1.80, 1.80, 5.50), "GLM Mistral eu": (1.31, 0.13, 4.11), "Large 4 eu": (0.65, 0.07, 1.96)}
AUT = {"mistral-small-2603": (0.14, 0.56), "mistral-embed-2312": (0.09, 0.0)}
def autres(t):
    u = t.get("usage") or {}
    return sum(((u.get(m) or {}).get("entree") or 0) * p + ((u.get(m) or {}).get("sortie") or 0) * q for m, (p, q) in AUT.items()) / 1e6
def cout(t, mod, p):
    e, c, s = cv.parts(t, mod)
    return ((e - c) * p[0] + c * p[1] + s * p[2]) / 1e6 + autres(t)
L, R = ch.tours_large4(), ch.tours_reference()
# Même jeu « tous » que cout_vitesse.main() : court-circuits, secours de la référence et échéances de Large 4 retirés.
Q = {q["id"]: q for q in ch.questions()}
sec_ref = {i for i, q in Q.items() if len(q["reponses"]) == 2 and q["reponses"][1]["reponse_de_secours"]}
sec_l4 = {i for i, t in L.items() if t["trace"].get("echeance")}
court = {i for i, t in L.items() if t["trace"].get("court_circuit")}
ids = [i for i in R if i not in court and i not in sec_ref and i not in sec_l4]
res = {}
for k, p in P.items():
    v = [cout(L[i], cv.L4, p) if k.startswith("Large") else cout(cv.sans_reecriture(R[i]), cv.GLM, p) for i in ids]
    res[k] = (st.mean(v), st.median(v))
print(f"tours : {len(ids)} (contrôle : 128 dans cout_vitesse.txt, jeu « tous »)")
for k, (m, md) in res.items():
    print(f"{k:16} moyenne {m:.4f} EUR/question, médiane {md:.4f} ; 21/mois {21*m:.1f} ; 100 {100*m:.1f} ; 300 {300*m:.1f} ; 1200 (plafond premium) {1200*m:.0f} EUR")
