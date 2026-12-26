"""API d'IntiReality : reçoit un modèle 3D, le prépare et fournit sa page et son QR code."""
import hmac
import os
import uuid
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_from_directory, url_for

from conversion import FORMATS, ModeleInvalide, preparer
from qr import creer_qr


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        MAX_CONTENT_LENGTH=50 * 1024 * 1024,
        SORTIE=Path(os.environ.get("OUTPUT_DIR", Path(__file__).parent / "output")),
        ADRESSE_PUBLIQUE=os.environ.get("PUBLIC_URL", "http://localhost:5000").rstrip("/"),
        JETON=os.environ.get("API_TOKEN", ""),
    )
    app.config.update(config or {})
    sortie = Path(app.config["SORTIE"]).resolve()
    sortie.mkdir(parents=True, exist_ok=True)

    def refuser(message: str, code: int):
        return jsonify(error=message), code

    @app.get("/health")
    def health():
        return {"status": "OK"}

    @app.post("/upload")
    def upload():
        recu = request.headers.get("Authorization", "").removeprefix("Bearer ")
        if not app.config["JETON"]:
            return refuser("API_TOKEN n'est pas défini sur le serveur", 503)
        if not hmac.compare_digest(recu.encode(), app.config["JETON"].encode()):
            return refuser("Jeton absent ou incorrect", 401)

        fichier = request.files.get("file")
        if fichier is None or not fichier.filename:
            return refuser("Aucun fichier reçu dans le champ « file »", 400)
        extension = Path(fichier.filename).suffix.lower()
        if extension not in FORMATS:
            return refuser(f"Formats acceptés : {', '.join(sorted(FORMATS))}", 415)

        identifiant = uuid.uuid4().hex
        try:
            modele = preparer(fichier.read(), extension, sortie / identifiant)
        except ModeleInvalide as erreur:
            return refuser(str(erreur), 422)

        base = app.config["ADRESSE_PUBLIQUE"]
        page = base + url_for("voir", identifiant=identifiant)
        creer_qr(page, sortie / f"{identifiant}.png")
        return jsonify(
            id=identifiant,
            model_url=f"{base}/output/{modele.name}",
            viewer_url=page,
            qr_code_url=f"{base}/output/{identifiant}.png",
        ), 201

    @app.get("/output/<nom>")
    def output(nom):
        return send_from_directory(sortie, nom)

    @app.get("/voir/<identifiant>")
    def voir(identifiant):
        for extension in (".glb", ".usdz"):
            if (sortie / f"{identifiant}{extension}").is_file():
                return render_template("voir.html", fichier=f"{identifiant}{extension}", format=extension[1:])
        abort(404)

    @app.errorhandler(404)
    def introuvable(_):
        return refuser("Introuvable", 404)

    @app.errorhandler(413)
    def trop_gros(_):
        return refuser("Le fichier dépasse 50 Mo", 413)

    return app
