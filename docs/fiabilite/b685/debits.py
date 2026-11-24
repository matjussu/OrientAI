"""B685 : débit par appel au cerveau GLM chez Mistral, sur les bancs v2w de novembre et le banc du 24/11."""
import glob, json, statistics, sys
R = '/home/matteo_linux/projets'
fichiers = sorted(set(glob.glob(f'{R}/OrientIA-wt-vitesse2/results/multiversion/2026-11-*/v2w*.jsonl')
                      + glob.glob(f'{R}/OrientIA-wt-fiches/results/multiversion/2026-11-24_*/*.jsonl')))
appels = []
for f in fichiers:
    if 'verdict' in f or 'lecture__' in f or 'chatgpt' in f:
        continue
    for x in open(f):
        try: t = json.loads(x)
        except Exception: continue
        for a in t.get('appels') or []:
            if a.get('modele') != 'zai-glm-5-3':
                continue
            appels.append({**a, 'f': f.split('/results/multiversion/')[1], 'id': t.get('id'), 'err': t.get('error')})
# Un même appel peut figurer dans deux fichiers (banc du 24/11 dans deux worktrees, tours « servie » du train 1
# recopiés du 16/11) : dédoublonné par question, durée et jetons.
vus, uniques = set(), []
for a in appels:
    k = (a['id'], a.get('secondes'), a.get('sortie'), a.get('entree'), a.get('cache'))
    if k not in vus:
        vus.add(k); uniques.append(a)
print(len(fichiers), 'fichiers', len(appels), 'appels GLM lus,', len(uniques), 'apres dedoublonnage')
appels = uniques
for f in fichiers: print('  ', f.split('/projets/')[1])
ok = [a for a in appels if a.get('sortie') and a.get('secondes')]
for a in ok: a['debit'] = a['sortie'] / a['secondes']
d = sorted(a['debit'] for a in ok)
q = lambda p: d[int(p * (len(d) - 1))]
print('debit sortie/secondes : n', len(d), 'min %.1f p1 %.1f p5 %.1f p10 %.1f med %.1f' % (d[0], q(.01), q(.05), q(.10), q(.5)))
s = sorted(a['secondes'] for a in appels if a.get('secondes'))
print('secondes : med %.1f p90 %.1f p99 %.1f max %.1f' % (s[len(s)//2], s[int(.9*(len(s)-1))], s[int(.99*(len(s)-1))], s[-1]))
print('-- 25 appels les plus lents en débit')
for a in sorted(ok, key=lambda a: a['debit'])[:25]:
    print('  %6.1f j/s  %6.1f s  sortie %5d rais %5s fin %-10s %s %s' % (a['debit'], a['secondes'], a['sortie'], a.get('raisonnement'), a.get('fin'), a['f'][:45], a['id']))
print('-- appels >= 100 s')
for a in sorted(appels, key=lambda a: -(a.get('secondes') or 0)):
    if (a.get('secondes') or 0) < 100: break
    print('  %6.1f s sortie %s rais %s fin %s debit %s %s %s' % (a['secondes'], a.get('sortie'), a.get('raisonnement'), a.get('fin'), round(a.get('debit', 0), 1), a['f'][:45], a['id']))
print('-- appels sans sortie')
for a in appels:
    if not a.get('sortie'): print('  ', {k: a.get(k) for k in ('secondes','sortie','fin','f','id','err')})
print('== options (proxy sur moyennes sans flux, premier octet compris)')
print('entree max', max(a.get('entree') or 0 for a in appels), 'entree med', sorted(a.get('entree') or 0 for a in appels)[len(appels)//2])
for P in (45, 60, 90, 120):
    c = [a for a in ok if a['secondes'] > P]
    print(f'plafond {P} s : coupes {len(c)} dont debit>=38 (reflexion normale, a tort) {sum(a["debit"]>=38 for a in c)}, lents<20 {sum(a["debit"]<20 for a in c)}')
for F in (15, 20, 25, 30):
    for W in (20, 30):
        c = [a for a in ok if a['debit'] < F and a['secondes'] > W + 1]
        print(f'debit<{F} sur {W} s : appels attrapes (si lent uniforme) {len(c)} ; jours', sorted({a["f"][:10] for a in c}))
