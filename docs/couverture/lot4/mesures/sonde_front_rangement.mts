// Sonde hors de l'arbre du front (copie de src/lib/panneau/domaines.ts, sha dcffccf32d57, OrientAI_Platform af34cb5) : appelle
// sa fonction rangement() sur les blocs `domaines` rendus par le back avant et après le lot 4. node --experimental-strip-types
import { readFileSync } from "node:fs"
const { rangement } = await import(process.argv[2])
const blocs = JSON.parse(readFileSync(process.argv[3], "utf8"))
for (const etat of ["avant", "apres"])
  for (const [id, b] of Object.entries(blocs[etat])) console.log(etat, id, JSON.stringify(rangement({ domaine: null, domaines: b })))
