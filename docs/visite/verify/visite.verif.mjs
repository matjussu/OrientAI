// Vérification d'interactions de la page « Visite de la base » (verify-kit v2, harness partagé).
//   node docs/visite/verify/visite.verif.mjs            (lit docs/visite/sortie, écrit les captures dans docs/visite/captures)
// Quatre rendus : 1200 et 390 px, clair et sombre. Dans chacun : 0 erreur console, aucun défilement horizontal,
// et les gestes de la page (filtre, point de carte, recherche, fiche, glossaire) produisent leur effet.
import { mkdtempSync, mkdirSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { startPreview, launchPage, makeCheck, settle } from '/home/matteo_linux/projets/.claude/verify-kit/harness.mjs';
import { preparerApercu } from './apercu.mjs';

const ici = dirname(fileURLToPath(import.meta.url));
const CAPTURES = process.env.VISITE_CAPTURES || join(ici, '..', 'captures');
mkdirSync(CAPTURES, { recursive: true });
const dossier = preparerApercu(mkdtempSync(join(tmpdir(), 'visite-')));
const srv = await startPreview({ command: `node /home/matteo_linux/projets/.claude/verify-kit/servir.mjs ${dossier} {port}` });
const { check, done } = makeCheck();

const RENDUS = [
  { nom: '1200-clair', device: { width: 1200, height: 900 }, theme: 'light' },
  { nom: '1200-sombre', device: { width: 1200, height: 900 }, theme: 'dark' },
  { nom: '390-clair', device: { width: 390, height: 844 }, theme: 'light', mobile: true },
  { nom: '390-sombre', device: { width: 390, height: 844 }, theme: 'dark', mobile: true },
];

try {
  for (const r of RENDUS) {
    const s = await launchPage({ device: r.device, hasTouch: !!r.mobile });
    const { page } = s;
    try {
      await page.emulateMedia({ colorScheme: r.theme });
      await page.goto(`${srv.baseUrl}/index.html`, { waitUntil: 'networkidle' });
      await settle(page, { waitFor: () => document.querySelectorAll('circle.pt').length > 0 });
      const t = `[${r.nom}]`;

      const fond = await page.evaluate(() => getComputedStyle(document.body).backgroundColor);
      check(r.theme === 'dark' ? fond !== 'rgb(245, 247, 249)' : fond === 'rgb(245, 247, 249)', `${t} fond du thème (${fond})`);
      const sha = await page.evaluate(() => D.base.sha.slice(0, 12));
      check(await page.locator('#empreinte').innerText().then((x) => x.includes(sha)), `${t} sha de la base affiché (${sha})`);
      const debord = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      check(debord <= 0, `${t} aucun défilement horizontal (débord ${debord} px)`);
      // Pleine page en tranches : un JPEG ne dépasse pas 65 535 px de haut, et au-delà Playwright écrit un fichier
      // VIDE sans lever d'erreur (mesuré le 03/10 sur la page à 390 px, rapport 2 : 0 octet). D'où le contrôle de taille.
      const hauteur = await page.evaluate(() => document.documentElement.scrollHeight);
      const largeur = await page.evaluate(() => document.documentElement.clientWidth);
      const TRANCHE = 12000;
      for (let i = 0, y = 0; y < hauteur; i++, y += TRANCHE) {
        const chemin = join(CAPTURES, `${r.nom}-${i + 1}.jpg`);
        await page.screenshot({ path: chemin, fullPage: true, type: 'jpeg', quality: 60,
          clip: { x: 0, y, width: largeur, height: Math.min(TRANCHE, hauteur - y) } });
        check(statSync(chemin).size > 10000, `${t} capture ${chemin.split('/').pop()} écrite (${statSync(chemin).size} octets)`);
      }

      // Filtre : choisir IFSI doit réduire le nombre de formations affichées.
      const avant = await page.locator('#compteur strong').first().innerText();
      const ifsi = await page.evaluate(() => String(D.codes.types.indexOf('ifsi')));
      await page.selectOption('#filtre-type', ifsi);
      const apres = await page.locator('#compteur strong').first().innerText();
      check(apres !== avant, `${t} filtre type : ${avant} -> ${apres} formations`);
      await page.selectOption('#filtre-type', '');

      // Point de carte : toucher le plus gros point doit lister ses formations.
      const boite = await page.evaluate(() => {
        const cs = [...document.querySelectorAll('#carte-metro circle.pt')];
        const c = cs.sort((a, b) => b.r.baseVal.value - a.r.baseVal.value)[0];
        c.scrollIntoView({ block: 'center', behavior: 'instant' });
        const b = c.getBoundingClientRect();
        return { x: b.x + b.width / 2, y: b.y + b.height / 2 };
      });
      await page.mouse.click(boite.x, boite.y);
      check(await page.locator('#detail-lieu li').count() > 0, `${t} un point touché liste ses formations`);

      // Recherche puis fiche : chaque ligne de chiffre porte une source ou dit qu'elle n'en a pas.
      await page.fill('#champ-recherche', 'infirmier');
      await page.waitForSelector('#resultats button', { timeout: 15000 });
      await page.locator('#resultats button').first().click();
      await page.waitForSelector('#fiche table tbody tr', { timeout: 30000 });
      const lignes = await page.locator('#fiche tbody tr').count();
      const sansSource = await page.evaluate(() => [...document.querySelectorAll('#fiche tbody tr')]
        .filter((tr) => !tr.children[2] || !tr.children[2].textContent.trim()).length);
      check(lignes > 0 && sansSource === 0, `${t} fiche ouverte : ${lignes} chiffres, chacun avec sa colonne source remplie`);
      const debordFiche = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      check(debordFiche <= 0, `${t} fiche ouverte sans défilement horizontal (débord ${debordFiche} px)`);
      if (r.nom.endsWith('clair')) {
        await page.locator('#recherche').screenshot({ path: join(CAPTURES, `${r.nom.split('-')[0]}-fiche.jpg`), type: 'jpeg', quality: 60 });
      }

      // Glossaire : un filtre masque une partie des entrées.
      const total = await page.locator('#liste-glossaire > div').count();
      await page.fill('#glossaire-filtre', 'places');
      const visibles = await page.locator('#liste-glossaire > div:not([hidden])').count();
      check(total > 0 && visibles > 0 && visibles < total, `${t} glossaire filtré : ${visibles} sur ${total}`);

      check(s.consoleErrors.length === 0, `${t} 0 erreur console${s.consoleErrors.length ? ' : ' + s.consoleErrors.join(' | ') : ''}`);
    } finally {
      await s.close();
    }
  }
} finally {
  srv.stop();
}
done();
