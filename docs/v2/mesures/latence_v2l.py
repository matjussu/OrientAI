"""Faisabilité v2m, point 6 : répartition du temps d'un tour sur les traces archivées (banc v2l et copie v2i).
Lecture seule. Rejouable depuis la racine : python3 docs/v2/mesures/latence_v2l.py results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl results/multiversion/2026-10-13_recette_v2l/v2i__vertical.jsonl
Champs lus : trace.latence_s (total, filtre, cerveau_et_verification), trace.appels_modele (secondes, finish_reason,
raisonnement, caracteres_texte), trace.outils (secondes). « Tours outils » = appels finis en tool_calls ; « 1re écriture »
= premier appel fini autrement ; « réécritures » = les suivants ; « résidu » = cerveau moins modèle moins outils
(vérificateur, orchestration)."""
import json,statistics as st,sys
def q(L): L=sorted(L); return f"med {st.median(L):.1f} p90 {L[int(.9*(len(L)-1))]:.1f} max {L[-1]:.1f} somme {sum(L):.0f}"
for f in sys.argv[1:]:
    L=[json.loads(l) for l in open(f)]
    L=[r for r in L if r.get('answer') and r.get('trace')]
    tot=[];filt=[];cer=[];outil_tc=[];ecr1=[];reecr=[];outils=[];resid=[];nreecr=[];nappels=[];rais=[];txt=[];rais_tc=[];rais_ecr=[];short=0
    for r in L:
        t=r['trace'];lat=t.get('latence_s') or {}
        if 'cerveau_et_verification' not in lat: short+=1; continue
        A=t['appels_modele']
        tc=[a for a in A if a['finish_reason']=='tool_calls']
        stp=[a for a in A if a['finish_reason']!='tool_calls']
        tot.append(lat['total']);filt.append(lat.get('filtre',0));cer.append(lat['cerveau_et_verification'])
        outil_tc.append(sum(a['secondes'] for a in tc))
        ecr1.append(stp[0]['secondes'] if stp else 0)
        reecr.append(sum(a['secondes'] for a in stp[1:]))
        nreecr.append(max(0,len(stp)-1))
        o=sum(x.get('secondes') or 0 for x in t['outils']);outils.append(o)
        resid.append(lat['cerveau_et_verification']-sum(a['secondes'] for a in A)-o)
        nappels.append(len(A))
        rais.append(sum(a.get('raisonnement',0) for a in A));txt.append(sum(a.get('caracteres_texte',0) for a in A))
        rais_tc.append(sum(a.get('raisonnement',0) for a in tc)); rais_ecr.append(sum(a.get('raisonnement',0) for a in stp))
    n=len(tot)
    print(f"== {f} n={n} (sans cerveau: {short})")
    for nom,v in [('total',tot),('filtre',filt),('cerveau+verif',cer),('modele tours outils',outil_tc),('modele 1re ecriture',ecr1),('modele reecritures',reecr),('outils (exec)',outils),('residu (verif, orchestration)',resid),('appels modele',nappels),('reecritures',nreecr)]:
        print(f"  {nom:32s} {q(v)}")
    S=sum(cer)
    print("  part du temps cerveau: tours outils %.0f%%, 1re ecriture %.0f%%, reecritures %.0f%%, outils %.0f%%, residu %.0f%%"%tuple(100*sum(x)/S for x in (outil_tc,ecr1,reecr,outils,resid)))
    print("  raisonnement chars: med %d, texte chars med %d; ratio global %.1f ; raisonnement tours outils %.0f%% / ecriture %.0f%%"%(st.median(rais),st.median(txt),sum(rais)/max(1,sum(txt)),100*sum(rais_tc)/sum(rais),100*sum(rais_ecr)/sum(rais)))
    print("  reponses avec >=1 reecriture: %d/%d"%(sum(1 for x in nreecr if x),n))

# Partie 2 (v2l seul) : ce qui pilote la durée, et ce qui déclenche les réécritures.
def rk(x):
    s = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
    for j, i in enumerate(s): r[i] = j
    return r
def sp(a, b): return round(st.correlation(rk(a), rk(b)), 2)
import collections
L = [json.loads(l) for l in open(sys.argv[1])]
sec, rais, txt, tot, mots, allr, etapes = [], [], [], [], [], [], []
declencheurs = collections.Counter(); non_adosses = collections.Counter()
for r in L:
    t = r["trace"]; A = t["appels_modele"]; stp = [a for a in A if a["finish_reason"] != "tool_calls"]
    sec.append(stp[0]["secondes"]); rais.append(stp[0]["raisonnement"]); txt.append(stp[0]["caracteres_texte"])
    tot.append(t["latence_s"]["total"]); mots.append(len(r["answer"].split())); allr.append(sum(a["raisonnement"] for a in A))
    etapes.append(len(t["etapes"]))
    if len(stp) > 1:
        for k, x in t["verifications"][0].items():
            if isinstance(x, list) and x and k not in ("adosses", "eleve"):
                declencheurs[k] += 1
    for na in t["verifications"][0].get("non_adosses") or []:
        non_adosses[na["unite"].split(":")[0]] += 1
print("== v2l, partie 2")
print("  spearman 1re écriture (s) ~ raisonnement de l'appel", sp(sec, rais), "; ~ texte", sp(sec, txt))
print("  raisonnement / texte de la 1re écriture, médiane %.1f" % st.median(a / max(1, b) for a, b in zip(rais, txt)))
print("  spearman total ~ raisonnement total", sp(tot, allr), "; ~ mots de la réponse", sp(tot, mots), "; ~ étapes", sp(tot, etapes))
z = sorted(zip(mots, tot)); n = len(z)
for i in range(4):
    part = z[i * n // 4:(i + 1) * n // 4]
    print("  quartile de mots %d-%d : latence médiane %.1f s" % (part[0][0], part[-1][0], st.median(t for _, t in part)))
print("  déclencheurs des réécritures (tours, un tour peut en avoir plusieurs) :", declencheurs.most_common())
print("  chiffres non adossés du 1er brouillon, par unité :", non_adosses.most_common())
