// Témoin §4.0, gratuit : bundle de prod servi par le vrai domaine, relais doublé dans la page pour le flux (aucun appel au moteur).
import { launchPage, makeCheck } from "/home/matteo_linux/projets/.claude/verify-kit/harness.mjs"
import { readFileSync } from "node:fs"
const PROD = "https://clairiere.eu"
const REEL = readFileSync(process.env.HOME + "/projets/OrientAI_Platform-wt-limite/src/lib/api/__fixtures__/trames_palier0_v2f.jsonl", "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)).find((x) => x.id === "F-R16" && x.turn === 0).trames.map((x) => (x.type === "done" ? { ...x, tour_id: "t", version: "v2t" } : x))
const { check, done } = makeCheck()
const s = await launchPage({ device: { width: 1280, height: 860 } })
const p = s.page
await p.addInitScript((REEL) => {
  window.__ask = 0
  const vrai = window.fetch.bind(window)
  window.fetch = (entree, init) => {
    const url = String(entree instanceof Request ? entree.url : entree)
    if (url.includes("/api/v1/titre")) return Promise.resolve(new Response(JSON.stringify({ titre: "Témoin" }), { status: 200, headers: { "content-type": "application/json" } }))
    if (!url.includes("/api/v1/ask/stream") || window.__laisser) return vrai(entree, init)
    window.__ask += 1
    if (window.__ask === 1) return Promise.resolve(new Response(JSON.stringify({ error: "occupée", code: "CONVERSATION_OCCUPEE" }), { status: 409, headers: { "content-type": "application/json" } }))
    const tr = REEL
    return Promise.resolve(new Response(tr.map((x) => `data: ${JSON.stringify(x)}\n\n`).join(""), { status: 200, headers: { "content-type": "text/event-stream" } }))
  }
}, REEL)
await p.goto(`${PROD}/`)
await p.waitForSelector('html[data-coquille="prete"]')
const r = await p.evaluate(async () => {
  window.__laisser = true
  const sonde = await fetch("/api/v1/sonde-duree?duree=1", { cache: "no-store" })
  const invalide = await fetch("/api/v1/ask/stream", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ question: "Témoin sans identifiant" }) })
  window.__laisser = false
  return { sonde: sonde.status, invalide: invalide.status, code: (await invalide.json()).code }
})
check(r.sonde === 404, `sonde-duree en prod : ${r.sonde}`)
check(r.invalide === 400 && r.code === "VALIDATION_ERROR", `relais de prod vivant, requête invalide refusée sans appel au moteur : ${r.invalide} ${r.code}`)
await p.locator(".cq-ordi").getByLabel("Votre question").fill("Question de témoin du site")
await p.locator(".cq-ordi").getByRole("button", { name: "Envoyer" }).click()
await p.waitForURL(/\/conversation\//)
const ligne = p.locator(".cq-ordi .etape.cours")
await p.locator(".cq-ordi .attente-claire").waitFor({ timeout: 8000 })
check((await ligne.innerText()).trim() === "Claire termine votre question précédente", "bundle de prod : ligne d'attente du renvoi")
check((await p.locator(".cq-ordi .attente-claire").innerText()) === "La vôtre partira juste après, vous n'avez rien à faire.", "bundle de prod : phrase d'attente du renvoi")
await p.locator(".cq-ordi .claire .actions-rep").last().waitFor({ timeout: 60000 })
const fil = await p.locator(".cq-ordi .fil").innerText()
const badge = (await p.locator(".cq-ordi .verifie").first().innerText()).trim()
console.log("BADGE", JSON.stringify(badge), [...badge].filter((c) => c.charCodeAt(0) > 126 || c === " ").map((c) => c.charCodeAt(0).toString(16)).join(" "))
check(/^D.après 3 fiches officielles$/u.test(badge.replace(/\s+/gu, " ")), `bundle de prod : badge lu sur son élément (${badge})`)
check(!fil.includes("Vérifié sur"), "bundle de prod : plus de « Vérifié sur »")
check((await p.locator(".cq-ordi .panne").count()) === 0, "bundle de prod : aucune panne après l'attente")
check((await p.evaluate(() => window.__ask)) === 2, "bundle de prod : une seule relance")
check(s.consoleErrors.filter((e) => !/status of 40[04]/.test(String(e))).length === 0 && s.consoleErrors.length <= 2, `console : ${JSON.stringify(s.consoleErrors).slice(0, 260)}`)
await p.screenshot({ path: process.argv[2] })
await s.close()
done()
