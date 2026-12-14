# 🏋️ Pepito Muscu

Appli Android pour noter ses programmes et ses charges de musculation, le plus simplement possible.

**📥 Installer l'appli : [Pépito Store](https://0xilos.github.io/pepito-store/)** (avec mises à jour automatiques via Obtainium)
Ou directement : [PepitoMuscu.apk (dernière version)](https://github.com/0xilos/pepito-muscu/releases/latest/download/PepitoMuscu.apk). Pour une mise à jour, installe la nouvelle version par-dessus : tes données restent.

## Fonctionnalités

- **Programmes** : jours (Push, Pull, Legs…), exercices, séries, répétitions et temps de repos en minutes. Modèle Push / Pull / Legs prêt à l'emploi.
- **Séance** : charges et répétitions de la dernière fois pré-remplies, tu coches ✓ chaque série. Le prochain jour à faire est indiqué « À suivre ».
- **Minuteur de repos** : démarre tout seul après chaque série, avec son et vibration.
- **Historique** : durée, nombre de séries et volume de chaque séance.
- **Progrès** : charge max, 1RM estimé, courbe d'évolution et records 🏆 par exercice.
- **Coach** 🎯 : un questionnaire (objectif, niveau, perfs, dispo, matériel, douleurs) et un programme sur mesure qui évolue par cycles :
  - 10 à 20 séries par muscle et par semaine, chaque muscle 2 fois par semaine ;
  - effort mesuré en « reps en réserve », de plus en plus intense au fil du cycle, puis une semaine de décharge ;
  - progression double : la charge conseillée monte quand tu atteins le haut de la fourchette de reps ;
  - variation dosée des exercices (mêmes exercices pendant ≈ 10-12 semaines, isolation renouvelée tous les 2 cycles, gros exercices tous les 3 cycles ou quand tu stagnes), volume ajusté par un bilan de fin de cycle ;
  - un espace pour décrire le physique que tu veux (esthétique, athlétique, massif, sec…) avec tes mots : le coach en déduit les muscles à prioriser ;
  - une **échéance** (1 mois, 3 mois, 6 mois, 1 an ou une date) : le coach cale le nombre de cycles, ton rythme de prise ou de perte de poids et la montée en charge du cardio sur ce délai, et te prévient si c'est trop court pour rester en bonne santé ;
  - la durée du programme (calculée d'après ton poids visé et le rythme conseillé), la date de fin et la suite ;
  - **cardio** : questionnaire (Luc-Léger, 5 km, 10 km, souffle, sèche, montagne), allures calculées sur ta VMA, plan semaine par semaine (80 % facile / 20 % intense, semaines allégées, affûtage avant le test), séances adaptées (endurance, seuil, VMA, navettes Luc-Léger, côtes, fractionné vélo/rameur), suivi et tests toutes les 4 semaines ;
  - suivi du poids et des perfs ;
  - une journée type de 3 à 5 repas avec des plats simples (porridge, poulet-riz, bolognaise maison, wraps thon, dahl…), des quantités calculées sur tes calories et des horaires ;
  - les prix Carrefour des ingrédients (relevés sur carrefour.fr, mis à jour chaque mois via `prix.json`), le coût de chaque repas et le budget nourriture du mois ;
  - les compléments qui valent le coup (créatine, whey, vitamine D, oméga-3, caféine) : à quoi ils servent, comment les prendre, prix et coût par mois ;
  - alimentation (calories, protéines, glucides, lipides) pour une prise de masse, une sèche ou un maintien, ajustée selon l'évolution de ton poids.
- **Compte cloud** (email + mot de passe) : tout est sauvegardé automatiquement. Sur un autre téléphone, tu te connectes et tu retrouves tout.
- Fonctionne sans réseau : la synchro se fait au retour d'internet.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `web/index.html` | **Le code de l'appli** (une seule page HTML/JS). C'est ce fichier qu'on modifie. |
| `android/` | Le conteneur Android : manifeste, code Java (WebView), icônes, SDK Firebase et scripts de compilation. |
| `android/make_android_html.py` | Fabrique la version Android à partir de `web/index.html` (ajoute le compte Firebase). |
| `android/make_icons.py` | Génère les icônes à partir de `logo/logo-source.png`. |
| `android/build.sh` | Compile et signe l'APK dans `dist/`. |
| `store.json` | La fiche de l'appli dans le Pépito Store (nom, icône, description). |
| `.github/workflows/publier.yml` | Compile, signe et publie la Release à chaque nouvelle version. |
| `logo/` | Le logo et le dessin d'origine de Pépito. |
| `prix.json` | Les prix Carrefour, téléchargés par l'appli à chaque ouverture. Procédure de mise à jour : `outils/MAJ_PRIX.md`. |
| `CHANGELOG.md` | L'historique des versions. |

## Cloud (Firebase)

- Projet Firebase `pepito-muscu` : authentification email/mot de passe et base Firestore (Europe, `eur3`).
- Données : `users/{uid}/docs/{programs | active | m_AAAA-MM}`. Chaque document a un champ `updatedAt`, et à la connexion le plus récent l'emporte.
- Règles de sécurité : chaque compte ne lit et n'écrit que ses propres données.

La clé `apiKey` visible dans le code n'est pas un secret : elle identifie seulement le projet. Ce sont les règles Firestore qui protègent les données.

## Compiler

```bash
sudo apt-get install -y android-sdk-platform-23 aapt apksigner zipalign dalvik-exchange
KEYSTORE=~/pepito-muscu-key.jks KEYPASS=... android/build.sh
```

⚠️ La **clé de signature n'est pas dans ce dépôt**, et c'est voulu. Il faut toujours signer avec la même clé, sinon Android refuse d'installer la mise à jour par-dessus l'ancienne version.

## Publier une nouvelle version

1. Augmente `android:versionCode` (+1) et `android:versionName` dans `android/AndroidManifest.xml`.
2. Ajoute la ligne dans `CHANGELOG.md`.
3. `git push` : GitHub compile, signe et publie la Release. Le Pépito Store et Obtainium la voient tout seuls.

Secrets du dépôt (Settings → Secrets and variables → Actions) : `KEYSTORE_B64` (la clé en base64 : `base64 -w0 ~/pepito-muscu-key.jks`) et `KEYPASS`.
