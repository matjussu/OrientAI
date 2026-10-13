import { describe, expect, it } from "vitest"
import { render } from "@testing-library/react"
import { readFileSync } from "node:fs"
const cas = JSON.parse(readFileSync(process.env.CAS_V2L ?? "cas_v2l.json", "utf8"))
import { Message } from "./Message"

// Rendu du front en prod (fb1ca08) sur les réponses réelles du banc v2l. Sonde jetable, hors dépôt.
const norm = (s: string) => s.replace(/\*\*/g, "").replace(/^- /gm, "").replace(/\s+/g, " ").trim()

describe("v2l dans le front fb1ca08", () => {
  for (const c of cas as { id: string; attendu: string; texte: string | null; content: string }[]) {
    it(`${c.id} (${c.attendu})`, () => {
      const { container } = render(
        <Message message={{ id: c.id, role: "assistant", content: c.content, createdAt: "2026-10-13T00:00:00.000Z" }} />,
      )
      const visible = (container.textContent ?? "").replace(/\s+/g, " ")
      const cadre = !!container.querySelector('aside[aria-label^="Soutien"]')
      if (c.attendu === "crise") expect(cadre).toBe(true)
      else expect(cadre).toBe(false)
      if (c.texte) {
        for (const ligne of c.texte.split("\n")) expect(visible).toContain(norm(ligne))
      }
    })
  }
})
