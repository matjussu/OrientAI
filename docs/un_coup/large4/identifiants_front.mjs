// Lancement depuis le worktree : node docs/un_coup/large4/identifiants_front.mjs. Applique la vraie regex du front (origin/main) au texte de N-01.0 prod.
import {readFileSync} from "fs"; import {execSync} from "child_process";
const src=execSync('git -C '+process.env.HOME+'/projets/OrientAI_Platform show origin/main:src/lib/clairiere/corps.ts').toString();
const m=src.match(/const IDENTIFIANT = (\/.*\/g)/)[1];
const IDENTIFIANT=eval(m);
const d=JSON.parse(readFileSync('results/un_coup/2026-11-03_combo/reponses.json'));
const r=d.questions.find(q=>q.id==='N-01.0').reponses.find(x=>x.bras==='prod');
const avant=r.reponse; const apres=avant.replace(IDENTIFIANT,'');
console.log('regex du front', m);
console.log('avant', (avant.match(/\[[a-z_]+:[^\]]+\]/g)||[]));
console.log('apres', (apres.match(/\[[a-z_]+:[^\]]+\]/g)||[]));
console.log('fiches_montrees', r.fiches_montrees);
console.log(apres.slice(0,700));
