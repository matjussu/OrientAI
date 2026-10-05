// Vérification de la page de revue des métiers (verify-kit v2, harness partagé).
//   REVUE_DIR=<dossier de revue-metiers.html> CAPTURES=<dossier> node docs/metiers/verify/revue.verif.mjs
// Page statique générée : servie telle quelle, lue en téléphone (390 px) et en bureau, clair et sombre.
import { startPreview, launchPage, makeCheck, gotoWithRetry, settle } from '/home/matteo_linux/projets/.claude/verify-kit/harness.mjs';

const dir = process.env.REVUE_DIR;
const captures = process.env.CAPTURES;
if (!dir || !captures) throw new Error('REVUE_DIR et CAPTURES sont requis');
const { check, done } = makeCheck();
const srv = await startPreview({ command: `python3 -m http.server {port} -d '${dir}'`, readyPath: '/revue-metiers.html' });

for (const device of ['mobile', 'desktop']) {
  for (const scheme of ['light', 'dark']) {
    const s = await launchPage({ device });
    await s.page.emulateMedia({ colorScheme: scheme });
    await gotoWithRetry(s.page, `${srv.baseUrl}/revue-metiers.html`, () => document.querySelectorAll('section.carte').length > 0);
    await settle(s.page);
    if (process.env.TEMOIN_DEBORDEMENT) {
      // Témoin : un bloc de 900 px doit faire rougir le contrôle de débordement (sinon il ne prouve rien).
      await s.page.evaluate(() => { const d = document.createElement('div'); d.style.width = '900px'; d.textContent = 'témoin'; document.querySelector('main').append(d); });
    }
    const m = await s.page.evaluate(() => ({
      cartes: document.querySelectorAll('section.carte').length,
      mentions: document.querySelectorAll('#licences ~ section.carte h3').length,
      debordement: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      larges: [...document.querySelectorAll('body *')].filter((e) => e.getBoundingClientRect().right > window.innerWidth + 1).length,
      fond: getComputedStyle(document.body).backgroundColor,
      titre: document.title,
      liensVides: [...document.querySelectorAll('a')].filter((a) => !a.getAttribute('href')).length,
    }));
    const tag = `${device}/${scheme}`;
    check(m.cartes === 23 + 14, `${tag} : 37 cartes (23 mentions, 14 étapes), vu ${m.cartes}`);
    check(m.debordement <= 0 && m.larges === 0, `${tag} : aucun défilement horizontal (écart ${m.debordement}, ${m.larges} éléments hors cadre)`);
    check(m.titre === 'Revue des métiers', `${tag} : titre`);
    check(m.liensVides === 0, `${tag} : aucun lien sans cible`);
    check((scheme === 'dark') === (m.fond === 'rgb(22, 22, 21)'), `${tag} : fond ${m.fond}`);
    await s.page.screenshot({ path: `${captures}/revue-${device}-${scheme}.png`, fullPage: false });
    if (device === 'mobile' && scheme === 'light') {
      await s.page.locator('#masters').scrollIntoViewIfNeeded();
      await settle(s.page);
      await s.page.screenshot({ path: `${captures}/revue-mobile-masters.png`, fullPage: false });
      await s.page.locator('#etapes').scrollIntoViewIfNeeded();
      await settle(s.page);
      await s.page.screenshot({ path: `${captures}/revue-mobile-etapes.png`, fullPage: false });
    }
    check(s.consoleErrors.length === 0, `${tag} : 0 erreur console (${s.consoleErrors.join(' | ')})`);
    await s.close();
  }
}
srv.stop();
done();
