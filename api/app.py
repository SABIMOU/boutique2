from flask import Flask
from routes.upload_routes import upload_bp
from utils.qrcode_util import generate_qrcode

app = Flask(__name__)
app.register_blueprint(upload_bp)

@app.route("/health", methods=["GET"])
def health_check():
    return {"status": "OK"}
