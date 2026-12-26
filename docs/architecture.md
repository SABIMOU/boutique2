# Architecture

```
navigateur ──> nginx ──┬── /output, /voir, /static ──> api (Flask) ──> volume « modeles »
                       └── le reste ─────────────────> wordpress ───> db (MariaDB)

poste d'administration ── 127.0.0.1:5000/upload ─────> api
```

## Envoi d'un modèle

1. L'API vérifie le jeton, l'extension et le contenu du fichier.
2. Un OBJ est converti en GLB. Un GLB ou un USDZ est gardé tel quel.
3. Le fichier est rangé sous un identifiant aléatoire : le nom d'origine n'est jamais utilisé.
4. Un QR code menant à `/voir/<identifiant>` est créé.

## Choix

- L'envoi n'est pas exposé par nginx et demande un jeton : seule la boutique ou son administrateur doit publier.
- Sans `API_TOKEN` ni `DB_PASSWORD`, Docker Compose refuse de démarrer. Aucun mot de passe n'est écrit dans le dépôt.
- WordPress, la base et les modèles sont dans des volumes Docker, séparés du code.
