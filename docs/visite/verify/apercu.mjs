// Prépare un aperçu servable de la page générée : à la publication, l'artifact enveloppe visite.html dans un
// squelette (doctype, charset, viewport, petite remise à zéro). On reproduit ce squelette ici, sans quoi le
// navigateur rendrait la page en mode quirks et la vérification porterait sur un autre rendu.
import { mkdirSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ici = dirname(fileURLToPath(import.meta.url));
export const SORTIE = resolve(process.env.VISITE_SORTIE || join(ici, '..', 'sortie'));

export function preparerApercu(dossier) {
  mkdirSync(dossier, { recursive: true });
  const page = readFileSync(join(SORTIE, 'visite.html'), 'utf8');
  writeFileSync(join(dossier, 'index.html'),
    '<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">' +
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' +
    '<style>:root{color-scheme:light}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>' +
    '</head><body>\n' + page + '\n</body></html>\n');
  copyFileSync(join(SORTIE, 'visite-valeurs.json'), join(dossier, 'visite-valeurs.json'));
  return dossier;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  console.log(preparerApercu(resolve(process.argv[2] || '/tmp/visite-apercu')));
}
