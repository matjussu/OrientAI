// Vérif d'interactions de la page de rendu (verify-kit v2). Depuis la racine OrientIA :
//   node docs/forme/verify/rendu.verif.mjs
import { startPreview, launchPage, makeCheck, gotoWithRetry, settle }
  from '/home/matteo_linux/projets/.claude/verify-kit/harness.mjs';

const { check, done } = makeCheck();
const srv = await startPreview({ command: 'node /home/matteo_linux/projets/.claude/verify-kit/servir.mjs docs/forme/rendu {port}', readyPath: '/apercu.html' });

for (const [device, scheme] of [['desktop', 'light'], ['mobile', 'dark']]) {
  const s = await launchPage({ device });
  await s.page.emulateMedia({ colorScheme: scheme });   // le harness n'a pas d'option de thème
  await gotoWithRetry(s.page, `${srv.baseUrl}/apercu.html`, () => document.querySelectorAll('.exemple').length > 0);
  await settle(s.page);
  const p = s.page;
  const t = `[${device}/${scheme}]`;

  check(await p.locator('.exemple').count() === 12, `${t} 12 exemples rendus`);
  check(await p.locator('#nav-cas a').count() === 8, `${t} 8 cas dans la navigation`);
  check(await p.locator('#comptes tbody tr').count() === 15, `${t} tableau des comptes : 3 corpus x (1 + 4 critères)`);
  check(await p.locator('#traces tbody tr:not(.groupe)').count() >= 8, `${t} étapes des 2 traces rendues`);
  check(await p.evaluate(() => document.fonts.check('16px Inter') && document.fonts.check('30px "Instrument Serif"')), `${t} polices chargées`);
  const largeur = await p.evaluate(() => [document.scrollingElement.scrollWidth, innerWidth]);
  check(largeur[0] <= largeur[1], `${t} pas de défilement horizontal (${largeur.join(' <= ')})`);
  const fond = await p.evaluate(() => getComputedStyle(document.body).backgroundColor);
  check(scheme === 'dark' ? fond === 'rgb(20, 20, 24)' : fond === 'rgb(247, 242, 233)', `${t} fond du thème (${fond})`);

  // Liens : uniquement des fiches officielles, au format de la base.
  const liens = await p.locator('.bloc .nom a').evaluateAll(as => as.map(a => a.href));
  const mauvais = liens.filter(h => !/^https:\/\/dossierappel\.parcoursup\.fr\/Candidats\/public\/fiches\/afficherFicheFormation\?g_ta_cod=\d+/.test(h) && !/^https:\/\/monmaster\.gouv\.fr\/formation\/\w+\/\w+\/detail$/.test(h));
  check(liens.length > 50 && mauvais.length === 0, `${t} ${liens.length} noms cliquables, tous vers une fiche officielle (${mauvais.length} autres)`);
  check(await p.locator('#cas-melange-V-INF-01-0 .plateforme').count() === 2, `${t} mélange : deux blocs Parcoursup et MonMaster`);

  // « Vérifié » : ouvert d'office seulement sur l'absence sans formation.
  const ouverts = await p.locator('details.verifie[open]').evaluateAll(ds => ds.map(d => d.closest('.exemple').id).sort());
  const attendus = await p.evaluate(() => DONNEES.exemples.filter(e => e.absence.length && e.etapes_proposees.length).map(e => `cas-${e.cas}-${e.id}-${e.tour}`).sort());
  check(ouverts.includes('cas-absence-G5-09-2') && JSON.stringify(ouverts) === JSON.stringify(attendus), `${t} « Vérifié » ouvert d'office sur les absences, et seulement là (${ouverts.join(',')})`);
  const premier = p.locator('details.verifie').first();
  await premier.locator('summary').click();
  check(await premier.evaluate(d => d.open), `${t} « Vérifié » se déplie au clic`);

  // Tri : colonne Taux d'accès du tableau G5-08 (14 lignes), décroissant puis croissant.
  const table = p.locator('#cas-tableau-G5-08-1 table.tri');
  const bouton = table.locator('th button', { hasText: "Taux d'accès" });
  check(await bouton.count() === 1, `${t} G5-08 : colonne Taux d'accès triable`);
  const col = await bouton.evaluate(b => +b.dataset.col);
  const lire = () => table.locator('tbody tr').evaluateAll((rs, c) => rs.map(r => r.cells[c].dataset.tri).filter(x => x !== '').map(Number), col);
  await bouton.click();
  const desc = await lire();
  await bouton.click();
  const asc = await lire();
  check(desc.length >= 10 && desc.every((v, i) => i === 0 || desc[i - 1] >= v), `${t} tri décroissant (${desc.slice(0, 4).join(',')}…)`);
  check(asc.every((v, i) => i === 0 || asc[i - 1] <= v) && asc[0] < desc[0], `${t} tri croissant (${asc.slice(0, 4).join(',')}…)`);

  // Longue liste : 10 visibles regroupées par établissement, puis « voir plus ».
  const longue = p.locator('#cas-longue-E02-0');
  const cachees = await longue.locator('tbody tr[hidden]:not(.groupe)').count();
  check(cachees === 17, `${t} E02 : 17 formations cachées sur 27`);
  await longue.locator('button[data-voir]').click();
  check(await longue.locator('tbody tr[hidden]').count() === 0, `${t} E02 : « voir plus » montre tout`);

  // Texte du modèle replié puis déplié.
  const lireTout = p.locator('#cas-texte-F-QSAN-18-0 button[data-lire]');
  await lireTout.click();
  check(!(await p.locator('#cas-texte-F-QSAN-18-0 .texte').evaluate(x => x.classList.contains('replie'))), `${t} texte du modèle dépliable`);
  check(await p.locator('#cas-tableau_modele-F-HSAN-02-0 .remplace').count() >= 1, `${t} tableau du modèle remplacé par le bloc`);

  check(s.consoleErrors.length === 0, `${t} 0 erreur console ${s.consoleErrors.join(' | ')}`);
  await s.close();
}
srv.stop();
done();
