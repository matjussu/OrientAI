# Caviardage avec modèle : diagnostic du 12/11/2026

Go de Jarvis (plafond dur 0,03 USD). Banc témoin jamais lu (150 cas), instrument corrigé : sortie brute du modèle et
passages gardés journalisés (`P1_temoin_journal.json`). Coût : 0,0112 USD. L'instrument s'est arrêté de lui-même : « le
modèle n'a rien apporté (7 passages proposés, 0 gardé) ».

## Ce que fait le modèle (`mistral-small-2603`, consigne de `src/relecture/caviardage_modele.py`)

- 145 cas sur 150 : `{"retirer": []}`. Il ne voit aucun des 4 prénoms, 3 noms, 9 établissements, 4 employeurs restants.
- 5 cas, 7 passages : des PHRASES ENTIÈRES, qui contiennent déjà les étiquettes des règles (« Moi c'est [prénom] [nom],
  et mon père [prénom] [nom] », étiquette `prenom` ; « WhatsApp : [téléphone] si tu peux m'envoyer les débouchés du BTS
  bioanalyses », étiquette `lien`). La lecture stricte les rejette, à raison : les garder aurait effacé des phrases.

Conclusion : la première mesure (fuites identiques aux règles seules) venait du modèle, pas de la lecture. Ce modèle,
avec cette consigne, ne fait pas la tâche. Le caviardage reste aux règles seules, et les cibles ne tiennent pas sur le
banc jamais lu (B383) : **pas de copie de texte en prod**.

## Pistes (aucune engagée, chacune sur go)

1. Question fermée plutôt que liste libre : le code propose des candidats (mots à majuscule hors lexique de formations,
   mots qui suivent « je suis », « mon lycée »...) et le modèle répond oui ou non pour chacun.
2. Un modèle plus fort sur ce seul chemin : il ne sert que pour les tours copiés (comptes qui ont la case), pas pour
   tous les tours.
3. Règles : relevé au passage dans le journal, « mon insta c'est @lea.dessine » devient « c'[e-mail] » (le motif
   e-mail avale « est @lea.dessine »). Retiré, mais mal étiqueté et avec un reste.
