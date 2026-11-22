/**
 * Témoin du §6.3 (procédure de prod V3b) : le panneau en prod, back V3b déployé (0688b624), front 960cdac5.
 * Sans tour payant : « Mes possibilités » pré-remplie, fiches tirées par la vraie route de prod (/api/v2/fiches).
 * - fiche neuve d'école (ESSEC, programme grande école) : bouton « Voir sur l'Onisep » (téléphone : « Onisep ») vers sa
 *   page Onisep, section « L'école et son diplôme » non vide, aucune rubrique nationale ;
 * - fiche Parcoursup enrichie (ESSEC, BBA) : section présente, bouton Parcoursup gardé ;
 * - fiche d'apprentissage gratuite (ASCENCIA, R2) : la ligne du prix dit « gratuit pour l'apprenti » d'abord ;
 * - fiche du site de Dauphine : aucune section d'école, section d'université présente (inchangée).
 * 0 erreur de page, 0 erreur console, route en 200. Captures à relire.
 */
import { launchPage, makeCheck, settle } from "/home/matteo_linux/projets/.claude/verify-kit/harness.mjs"

const PROD = "https://clairiere.eu"
const CAPTURES = process.env.CAPTURES
const { check, done } = makeCheck()
const t = new Date().toISOString()
const item = (id, nom, espace, etablissement) => ({ id, ajoute_le: t, maj_le: t, instantane: { nom, espace, etablissement } })
const CAS = [
  { id: "univ:e503246ef39", espace: "univ", nom: "ESSEC Business School : diplôme du programme grande école", etab: "ESSEC", titre: "ESSEC Business School" },
  { id: "psup:26156", espace: "psup", nom: "Formation des écoles de commerce et de management", etab: "ESSEC", titre: "Formation des écoles de commerce" },
  { id: "psup_app:48138", espace: "psup_app", nom: "Formation des écoles de commerce et de management Bac + 3", etab: "ASCENCIA", titre: "Formation des écoles de commerce" },
  { id: "univ:df136697919", espace: "univ", nom: "Mathématiques-Informatique - 2e année de Licence", etab: "Dauphine", titre: "Mathématiques-Informatique" },
]
for (const appareil of ["desktop", "mobile"]) {
  const s = await launchPage({ device: appareil, hasTouch: appareil === "mobile", navigateur: "chromium",
    initStorage: { orientai_profile_v1: JSON.stringify({ version: 1, profile: { firstName: "Verif", audience: "lyceen" } }),
      orientai_possibilites_v1: JSON.stringify({ version: 1, items: CAS.map((c) => item(c.id, c.nom, c.espace, c.etab)) }) } })
  const p = s.page
  const erreurs = [], erreursPage = [], route = []
  p.on("console", (m) => m.type() === "error" && erreurs.push(m.text()))
  p.on("pageerror", (e) => erreursPage.push(String(e)))
  p.on("response", (r) => r.url().includes("/api/v2/fiches") && route.push(r.status()))
  await p.goto(`${PROD}/mes-possibilites`, { waitUntil: "networkidle" })
  if (!(await p.locator("h1").count())) await p.reload({ waitUntil: "networkidle" })
  await p.locator("button:visible", { hasText: "Mathématiques-Informatique" }).first().waitFor({ timeout: 45000 })
  await settle(p)
  for (const [i, c] of CAS.entries()) {
    // La carte d'une fiche du site d'université ne porte que son nom (établissement écrit sous la carte, hors du bouton,
    // capture du §2) : filtre d'établissement sur les cartes qui le portent ; il est contrôlé sur la fiche ouverte.
    const tous = p.locator("button:visible").filter({ hasText: c.titre })
    const bouton = (c.espace === "univ" && !c.id.startsWith("univ:e") ? tous : tous.filter({ hasText: c.etab })).first()
    check((await bouton.count()) === 1, `${appareil} : ${c.id} listée (« ${c.titre} », ${c.etab})`)
    await bouton.click()
    const fiche = p.locator(".fiche:visible").last()
    await fiche.locator(".fiche-pied").waitFor({ timeout: 30000 })
    await settle(p)
    const texte = await fiche.innerText()
    const titre = texte.split("\n").filter(Boolean).slice(1, 2).join("")
    check(titre.startsWith(c.titre) && texte.includes(c.etab), `${appareil} : ${c.id} ouverte, « ${titre.slice(0, 80)} »`)
    const section = fiche.locator('[data-section="selon-ecole"]')
    const pied = (await fiche.locator(".fiche-pied a").last().innerText()).trim()
    const lignes = await section.locator("li").allInnerTexts()
    if (c.id === "univ:e503246ef39") {
      const attendu = appareil === "desktop" ? "Voir sur l'Onisep" : "Onisep"
      const lien = await fiche.locator(".fiche-pied a").last().getAttribute("href")
      check(pied === attendu && /onisep\.fr/.test(lien || ""), `${appareil} : école neuve, bouton « ${pied} » vers ${(lien || "").slice(0, 60)}`)
      check(lignes.length > 0, `${appareil} : école neuve, « L'école et son diplôme » en ${lignes.length} lignes (${lignes.slice(0, 2).join(" / ").slice(0, 120)})`)
      check(!texte.includes("ont reçu une proposition"), `${appareil} : école neuve, aucune rubrique nationale`)
    } else if (c.id === "psup:26156") {
      check((await section.count()) === 1 && lignes.length > 0, `${appareil} : Parcoursup enrichie, section présente (${lignes.length} lignes)`)
      check(pied.includes("Parcoursup"), `${appareil} : Parcoursup enrichie, bouton « ${pied} » gardé`)
    } else if (c.id === "psup_app:48138") {
      const prix = lignes.find((l) => l.startsWith("Prix")) || ""
      check(/^Prix : gratuit pour l'apprenti/.test(prix), `${appareil} : apprentissage R2, « ${prix.slice(0, 90)} »`)
    } else {
      check((await section.count()) === 0, `${appareil} : Dauphine, aucune section d'école`)
      check((await fiche.locator('[data-section="selon-universite"]').count()) === 1, `${appareil} : Dauphine, section d'université présente`)
    }
    if (CAPTURES) await p.screenshot({ path: `${CAPTURES}/${appareil}-${i + 1}.png` })
    await p.keyboard.press("Escape")
    await settle(p)
  }
  check(route.length > 0 && route.every((x) => x === 200), `${appareil} : route des fiches en prod ${route.join(",")}`)
  check(erreursPage.length === 0, `${appareil} : 0 erreur de page (${erreursPage.slice(0, 2).join(" | ")})`)
  check(erreurs.length === 0, `${appareil} : 0 erreur console (${erreurs.slice(0, 2).join(" | ")})`)
  await s.close()
}
done()
