/**
 * Témoin du §2 (procédure de prod V3b) : le front de prod, après la fusion de #191, sert le panneau comme avant.
 * Sans tour payant : « Mes possibilités » pré-remplie dans le stockage du navigateur, chaque fiche ouverte par
 * « Ouvrir la fiche », données tirées par la vraie route de prod (navigateur -> Vercel -> Railway, /api/v2/fiches).
 * Le back n'envoie pas encore « selon_ecole » : aucune section d'école attendue. Fiches : une Parcoursup (IUT de Nantes),
 * la Parcoursup de Dauphine, une du site de Dauphine. 0 erreur de page, 0 erreur console, route en 200.
 */
import { launchPage, makeCheck, settle } from "/home/matteo_linux/projets/.claude/verify-kit/harness.mjs"

const PROD = "https://clairiere.eu"   // front de prod (alias du déploiement ; témoins du 02/11 au 18/11)
const CAPTURES = process.env.CAPTURES
const { check, done } = makeCheck()
const maintenant = new Date().toISOString()
const item = (id, nom, espace, etablissement) => ({ id, ajoute_le: maintenant, maj_le: maintenant,
  instantane: { nom, espace, etablissement } })
const FICHES = [
  item("psup:5482", "BUT - Informatique", "psup", "I.U.T. Nantes"),
  item("psup:25821", "Licence Dauphine (Parcoursup)", "psup", "Université Paris Dauphine - PSL"),
  item("univ:df136697919", "Formation du site de Dauphine", "univ", "Université Paris Dauphine - PSL"),
]
for (const appareil of ["desktop", "mobile"]) {
  const s = await launchPage({ device: appareil, hasTouch: appareil === "mobile", navigateur: "chromium",
    initStorage: { orientai_profile_v1: JSON.stringify({ version: 1, profile: { firstName: "Verif", audience: "lyceen" } }),
      orientai_possibilites_v1: JSON.stringify({ version: 1, items: FICHES }) } })
  const p = s.page
  const erreurs = [], erreursPage = [], route = []
  p.on("console", (m) => m.type() === "error" && erreurs.push(m.text()))
  p.on("pageerror", (e) => erreursPage.push(String(e)))
  p.on("response", (r) => r.url().includes("/api/v2/fiches") && route.push(r.status()))
  await p.goto(`${PROD}/mes-possibilites`, { waitUntil: "networkidle" })
  if (!(await p.locator("h1").count())) await p.reload({ waitUntil: "networkidle" })
  // Chaque formation est visée par le nom que la route de prod lui rend (une fiche à deux domaines paraît deux fois dans
  // la frise : un compte de boutons ne dirait rien ; mesure du 20/11, psup:25821 en Informatique et en Maths).
  const NOMS = ["BUT Informatique", "Formation valant grade de licence, Mathématique", "Mathématiques-Informatique"]
  await p.locator("button:visible", { hasText: NOMS[0] }).first().waitFor({ timeout: 45000 })
  await settle(p)
  for (let i = 0; i < 3; i++) {
    const bouton = p.locator("button:visible", { hasText: NOMS[i] }).first()
    check((await bouton.count()) === 1, `${appareil} : ${FICHES[i].id} listée sous « ${NOMS[i]} »`)
    await bouton.click()
    const fiche = p.locator(".fiche:visible").last()
    await fiche.locator(".fiche-pied").waitFor({ timeout: 30000 })
    await settle(p)
    const texte = await fiche.innerText()
    const titre = texte.split("\n").filter(Boolean).slice(1, 2).join("")
    check(texte.length > 200 && titre.startsWith(NOMS[i]), `${appareil} : ${FICHES[i].id} ouverte, titre « ${titre.slice(0, 80)} », ${texte.length} caractères`)
    check((await fiche.locator('[data-section="selon-ecole"]').count()) === 0, `${appareil} : ${FICHES[i].id}, aucune section d'école (back pas encore déployé)`)
    if (CAPTURES) await p.screenshot({ path: `${CAPTURES}/${appareil}-${i + 1}.png` })
    await p.keyboard.press("Escape")
    await settle(p)
  }
  check(route.length > 0 && route.every((c) => c === 200), `${appareil} : route des fiches en prod ${route.join(",")}`)
  check(erreursPage.length === 0, `${appareil} : 0 erreur de page (${erreursPage.slice(0, 2).join(" | ")})`)
  check(erreurs.length === 0, `${appareil} : 0 erreur console (${erreurs.slice(0, 2).join(" | ")})`)
  await s.close()
}
done()
