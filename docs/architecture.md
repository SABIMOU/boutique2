## Architecture

- L'utilisateur envoie un fichier depuis WooCommerce.
- L'API convertit le fichier en USDZ/GLB.
- Génère un QR Code.
- Envoie par mail au client.
- Architecture conteneurisée avec Docker + NGINX + Traefik.

## Conteneurs
- api (Flask)
- nginx
- wordpress (WooCommerce)
- traefik
