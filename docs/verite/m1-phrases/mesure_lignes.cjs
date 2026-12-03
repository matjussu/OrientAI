// Sonde : nombre de lignes d'un texte dans une boîte de largeur donnée, police du site (Atkinson Hyperlegible Next,
// woff2 du dépôt du site), lu par Chromium headless. Entrée : JSON [{id, texte, largeur, taille, graisse}] sur stdin.
const { chromium } = require(process.env.SITE + "/node_modules/@playwright/test");
const fs = require("fs");
(async () => {
  const cas = JSON.parse(fs.readFileSync(0, "utf8"));
  const dir = process.env.SITE + "/public/fonts/atkinson-hyperlegible-next/";
  const faces = fs.readdirSync(dir).filter((f) => f.endsWith(".woff2"))
    .map((f) => `@font-face{font-family:'AHN';src:url(data:font/woff2;base64,${fs.readFileSync(dir + f).toString("base64")}) format('woff2');font-weight:200 800}`).join("\n");
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 375, height: 800 } });
  await p.setContent(`<style>${faces} body{margin:0;font-family:'AHN'} div{line-height:1.25;overflow-wrap:break-word}</style><div id="d"></div>`);
  const out = [];
  for (const c of cas) {
    const r = await p.evaluate(async (c) => {
      await document.fonts.load(`${c.graisse || 400} ${c.taille}px AHN`, c.texte);
      const d = document.getElementById("d");
      Object.assign(d.style, { width: c.largeur + "px", fontSize: c.taille + "px", fontWeight: String(c.graisse || 400),
        letterSpacing: c.espacement || "normal" });
      d.textContent = c.texte;
      const lh = parseFloat(getComputedStyle(d).lineHeight);
      return { lignes: Math.round(d.getBoundingClientRect().height / lh), police: document.fonts.check(`${c.taille}px AHN`) };
    }, c);
    out.push({ id: c.id, ...r, largeur: c.largeur, taille: c.taille, car: c.texte.length, texte: c.texte });
  }
  console.log(JSON.stringify(out, null, 1));
  await b.close();
})();
