// Régression visuelle de la page « Visite de la base » (verify-kit v2). Baselines dans __baselines__, commitées.
//   node docs/visite/verify/apercu.mjs /tmp/visite-apercu
//   VK_TEST_DIR=$PWD/docs/visite/verify VK_BASE_URL=http://localhost:4391 \
//   VK_SERVER='node ~/projets/.claude/verify-kit/servir.mjs /tmp/visite-apercu 4391' \
//   ~/projets/.claude/verify-kit/node_modules/.bin/playwright test --config ~/projets/.claude/verify-kit/visual.config.mjs
// Les baselines décrivent la base 43bd6039c36d : une base neuve change des chiffres, donc les captures. Les régénérer
// alors (--update-snapshots), une fois la page relue.
import { test, expect } from '/home/matteo_linux/projets/.claude/verify-kit/test.mjs';
import { settle } from '/home/matteo_linux/projets/.claude/verify-kit/harness.mjs';

const RENDUS = [
  { nom: '1200-clair', viewport: { width: 1200, height: 900 }, theme: 'light' },
  { nom: '1200-sombre', viewport: { width: 1200, height: 900 }, theme: 'dark' },
  { nom: '390-clair', viewport: { width: 390, height: 844 }, theme: 'light' },
  { nom: '390-sombre', viewport: { width: 390, height: 844 }, theme: 'dark' },
];

for (const r of RENDUS) {
  test(`visite ${r.nom}`, async ({ page }) => {
    await page.setViewportSize(r.viewport);
    await page.emulateMedia({ colorScheme: r.theme });
    await page.goto('/index.html');
    await settle(page, { waitFor: () => document.querySelectorAll('circle.pt').length > 0 });
    // La date de génération change à chaque régénération : masquée, comme le sha qu'on vérifie ailleurs.
    const masque = [page.locator('#empreinte')];
    await expect(page).toHaveScreenshot(`${r.nom}-haut.png`, { fullPage: false, mask: masque });
    await expect(page.locator('#carte')).toHaveScreenshot(`${r.nom}-carte.png`);
    // Le plan porte la seule grande surface à la couleur d'accent : sans lui, une dérive de palette passe à 390 px
    // (témoin du 03/10 : accent changé, 390-clair restait vert, l'accent couvrant moins de 1 % des deux autres captures).
    await expect(page.locator('#plan')).toHaveScreenshot(`${r.nom}-plan.png`);
  });
}
