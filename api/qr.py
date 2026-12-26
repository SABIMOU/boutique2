from pathlib import Path

import qrcode


def creer_qr(texte: str, chemin: Path) -> None:
    qrcode.make(texte).save(chemin)
