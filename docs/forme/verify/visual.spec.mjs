// Régression visuelle de la page de rendu (verify-kit v2), baselines dans __baselines__/.
import { test, expect } from '/home/matteo_linux/projets/.claude/verify-kit/test.mjs';
import { settle } from '/home/matteo_linux/projets/.claude/verify-kit/harness.mjs';

const ZONES = [
  ['haut', null],
  ['liste-F-R16', '#cas-liste-F-R16-0'],
  ['tableau-G5-08', '#cas-tableau-G5-08-1'],
  ['fiche-F-HSAN-21', '#cas-fiche-F-HSAN-21-0'],
  ['melange-V-INF-01', '#cas-melange-V-INF-01-0'],
  ['absence-G5-09', '#cas-absence-G5-09-2'],
];
for (const [largeur, h, tag] of [[1280, 900, 'desktop'], [390, 844, 'mobile']]) {
  for (const [nom, sel] of ZONES) {
    test(`${tag} ${nom}`, async ({ page }) => {
      await page.setViewportSize({ width: largeur, height: h });
      await page.goto('/apercu.html');
      await settle(page, { waitFor: () => document.querySelectorAll('.exemple').length === 12 });
      // La ligne d'attente défile (animation A) : masquée, elle est vérifiée par le harness.
      const masque = [page.locator('#ligne-etape')];
      if (sel) await expect(page.locator(sel)).toHaveScreenshot(`${tag}-${nom}.png`, { mask: masque });
      else await expect(page).toHaveScreenshot(`${tag}-${nom}.png`, { mask: masque });
    });
  }
}
