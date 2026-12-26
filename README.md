# IntiReality

Boutique WordPress et API Python pour présenter des modèles 3D : on envoie un fichier, l'API le prépare et renvoie une page 3D et le QR code qui l'ouvre. Sur un téléphone compatible, la page propose aussi de placer l'objet dans la pièce en réalité augmentée.

## Composants

| Conteneur | Rôle |
|---|---|
| `api` | Flask et Gunicorn. Reçoit les fichiers GLB, OBJ et USDZ, convertit les OBJ en GLB avec trimesh, crée la page et le QR code |
| `wordpress` | Le site de la boutique |
| `db` | MariaDB |
| `nginx` | Point d'entrée : pages 3D vers l'API, le reste vers WordPress |

Le détail est dans [docs/architecture.md](docs/architecture.md).

## Lancer

```bash
cp .env.example .env      # puis renseigner DB_PASSWORD et API_TOKEN
docker compose up -d --build
```

WordPress s'installe sur http://localhost:8080. Pour publier un modèle, depuis la même machine :

```bash
curl -H "Authorization: Bearer $API_TOKEN" -F file=@chaise.obj http://localhost:5000/upload
```

```json
{
  "id": "51ec…",
  "model_url": "http://localhost:8080/output/51ec….glb",
  "viewer_url": "http://localhost:8080/voir/51ec…",
  "qr_code_url": "http://localhost:8080/output/51ec….png"
}
```

Pour que les QR codes marchent sur un téléphone, `PUBLIC_URL` doit être une adresse qu'il peut joindre. La réalité augmentée demande en plus HTTPS.

## Tests

```bash
cd api
pip install -r requirements-dev.txt
python -m pytest
```

## Ce qui n'est pas fait

- WooCommerce n'est pas installé et la boutique n'appelle pas encore l'API : l'envoi se fait à la main.
- Pas d'e-mail au client, ni de HTTPS dans la configuration nginx fournie.
- Les USDZ ne sont pas convertis : ils ne s'ouvrent que sur iPhone et iPad. Les textures d'un OBJ, rangées dans des fichiers séparés, sont ignorées.
- La réalité augmentée n'a pas été essayée sur un vrai téléphone.

## Crédits

Le dossier `boutique/` est une copie de WordPress 6.8 sans modification (GPL). Il n'est plus utilisé : Docker prend l'image officielle. L'affichage 3D utilise [model-viewer](https://modelviewer.dev) de Google (Apache 2.0), copié dans `api/static/`.
