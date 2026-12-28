# Kpata AI, application Expo

Testée avec **Expo Go SDK 58**, la version du Play Store en décembre 2026.

```bash
npm install
npx expo start          # puis scanner le QR code avec Expo Go
npx expo start --tunnel # si le téléphone et le PC ne sont pas sur le même Wi-Fi
```

1. Installer **Expo Go** depuis le Play Store.
2. Lancer le serveur (`uvicorn mobile.serveur:app --host 0.0.0.0 --port 8000`, ou Colab
   pour la voix et la traduction).
3. Dans **Commerce > Connexion à l'IA**, coller l'adresse du serveur. Sur le même Wi-Fi :
   `192.168.x.x:8000`. Sans adresse,
   l'application montre un exemple (`src/exemple.json`, fait par `scripts/exemple_mobile.py`).

`npm run verifier` contrôle le code.

**Message « Project is incompatible with this version of Expo Go »** : le Play Store
passera au SDK 59 début janvier 2027. Mettre alors le projet à jour avec
`npx expo install expo@^59.0.0` puis `npx expo install --fix`.

## Fabriquer l'APK

`npx eas-cli@latest build -p android --profile preview`, avec un compte Expo. L'APK
s'ouvre sans Expo Go et sans PC. Android y refuse les adresses en `http://` : il faut un
serveur en `https://`.

Sous Windows, `git clone file:///` échoue : fixer `EAS_NO_VCS=1` et `EAS_PROJECT_ROOT` au
chemin complet de ce dossier, puis contrôler l'archive avec `eas build:inspect -s archive`.

## Organisation

- `App.tsx` : le parcours. `src/ecrans.tsx` : créer une affiche. `src/maison.tsx` : accueil, menu, commerce.
- `src/Affiche.tsx` : les six styles, dessinés sur le téléphone.
- `src/annonce.ts` : l'annonce faite à la main, sans serveur. `src/api.ts` : le serveur.
- `src/carnet.ts` : ce qui est gardé sur le téléphone.
