/**
 * Lot fiches justes (ordre 2026-11-24-0720), témoin de prod du site : sur clairiere.eu, au téléphone (390 x 844, Chromium).
 * - univ:ebb1200083c (HEC, diplôme de l'École polytechnique, B571) : la route de prod porte `ecole.delivre_par` ; la fiche
 *   est titrée « MSc, délivré par l'École polytechnique » et dit « Lieu de la formation : École des Hautes Études
 *   Commerciales de Paris » ;
 * - psup:30821 (ISEN, gabarit vide, B572 et FJ-04) : titre « Bachelor d'une école d'ingénieurs, entrée après le bac,
 *   diplôme de niveau bac + 3 », jamais « Formation Bac + 3 » ;
 * - psup:26156 (ESSEC) : aucune ligne « Lieu de la formation » (ce qui ne doit pas changer) ;
 * - 0 erreur de la page, 0 message d'erreur à la console.
 * Aucun tour payant : seul le flux de conversation est simulé (fluxOuvert), les fiches viennent de la VRAIE route
 * /api/v2/fiches de la prod, et le script vérifie qu'elles sont passées par le réseau.
 *
 *   [BASE=https://clairiere.eu] [CAPTURES=dossier] node verify/fiches-justes-prod.verif.mjs
 */
import { mkdirSync } from "node:fs"

import { launchPage, makeCheck } from "/home/matteo_linux/projets/.claude/verify-kit/harness.mjs"

import { fluxOuvert } from "./clairiere/etats-lot1.mjs"

const BASE = process.env.BASE || "https://clairiere.eu"
const CAPTURES = process.env.CAPTURES || null
const { check, done } = makeCheck()
const HEC = "univ:ebb1200083c"
const ISEN = "psup:30821"
const ESSEC = "psup:26156"
const carte = (id, nom, etablissement, commune) => ({
  id, espace: id.split(":")[0], nom, specialite: null, etablissement, commune, apprentissage: false, lien: null,
  type: "autre", type_libelle: null, domaine: null, domaines: { principaux: [], secondaires: [], double_diplome: false },
  selectivite: "selective", chiffres: [],
})
const TRAMES = [
  { type: "sources", sources: [] },
  { type: "formations", blocs: [{ plateforme: "parcoursup", forme: "liste", groupe_par_etablissement: false, formations: [
    carte(HEC, "École des Hautes Études Commerciales de Paris : Master of Science and Technology, entrée après un bac+3",
      "École des Hautes Études Commerciales de Paris", "Jouy-en-Josas"),
    carte(ISEN, "Bachelor d'une école d'ingénieurs, entrée après le bac, diplôme de niveau bac + 3", "ISEN Méditerranée", "Toulon"),
    carte(ESSEC, "Formation des écoles de commerce et de management", "ESSEC Business School", "Cergy"),
  ] }], tableaux_remplaces: [] },
  { type: "token", content: "Voici trois fiches.\n\nSources :\n" },
  { type: "done", latency_ms: 1200, conversation_id: "7b2e3d4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f", version: "v2w", secours: "aucun",
    court_circuit: false, aide: null, tour_id: "tour-fiches-justes" },
]
if (CAPTURES) mkdirSync(CAPTURES, { recursive: true })
const finAnimations = (page) =>
  page.evaluate(() => Promise.all(document.getAnimations().filter((a) => a.effect?.getTiming().iterations !== Infinity).map((a) => a.finished.catch(() => null))))

const s = await launchPage({ device: { width: 390, height: 844 }, hasTouch: true, navigateur: "chromium" })
const p = s.page
p.setDefaultTimeout(30000)
const erreurs = []
const erreursPage = []
p.on("console", (m) => m.type() === "error" && erreurs.push(m.text()))
p.on("pageerror", (e) => erreursPage.push(String(e)))
const recues = new Map()
p.on("response", async (r) => {
  if (!r.url().includes("/api/v2/fiches")) return
  try {
    for (const f of (await r.json()).fiches ?? []) recues.set(f.id, f)
  } catch {
    /* corps illisible : la vérification plus bas le dira */
  }
})
await fluxOuvert(p, TRAMES)
await p.route("**/api/v1/titre", (r) => r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ titre: "Fiches" }) }))
await p.goto(BASE + "/")
await p.waitForSelector('html[data-coquille="prete"]')
await p.locator(".cq-tel").getByLabel("Votre question").fill("Montre-moi ces fiches")
await p.locator(".cq-tel").getByRole("button", { name: "Envoyer" }).click()
await p.waitForURL(/\/conversation\//)
const fiche = p.locator(".cq-tel .fiche")

for (const id of [HEC, ISEN, ESSEC]) {
  if (await fiche.count()) {
    await p.keyboard.press("Escape")
    await finAnimations(p)
  }
  await p.locator(`.cq-tel a[href="#fiche-${id}"]`).click()
  await fiche.locator(".fiche-pied").waitFor()
  await finAnimations(p)
  const donnee = recues.get(id)
  check(Boolean(donnee), `${id} : fiche reçue de la route de prod /api/v2/fiches`)
  const titre = (await fiche.locator("h3").first().innerText()).trim()
  const texte = await fiche.innerText()
  if (id === HEC) {
    check(donnee?.ecole?.delivre_par?.nom === "l'École polytechnique", `${id} : delivre_par dans la donnée de prod (${JSON.stringify(donnee?.ecole?.delivre_par)})`)
    check(titre === "MSc, délivré par l'École polytechnique", `${id} : titre « ${titre} »`)
    check(texte.includes("Lieu de la formation : École des Hautes Études Commerciales de Paris"), `${id} : ligne « Lieu de la formation »`)
  } else if (id === ISEN) {
    check(titre === "Bachelor d'une école d'ingénieurs, entrée après le bac, diplôme de niveau bac + 3", `${id} : titre « ${titre} »`)
    check(!texte.includes("Formation Bac + 3"), `${id} : aucun « Formation Bac + 3 » dans la fiche`)
  } else {
    check(!texte.includes("Lieu de la formation"), `${id} : aucune ligne « Lieu de la formation » (ce qui ne doit pas changer)`)
  }
  if (CAPTURES) await p.screenshot({ path: `${CAPTURES}/prod-tel-${id.replace(":", "-")}.png` })
}
check(erreursPage.length === 0, `0 erreur de la page (${erreursPage.slice(0, 2).join(" | ")})`)
check(erreurs.length === 0, `0 erreur à la console (${erreurs.slice(0, 2).join(" | ")})`)
await s.close()
done()
