"""Vérifie les modèles reçus et convertit les fichiers OBJ en GLB."""
import io
import zipfile
from pathlib import Path

import trimesh

FORMATS = {".glb", ".obj", ".usdz"}


class ModeleInvalide(ValueError):
    pass


def obj_vers_glb(contenu: bytes) -> bytes:
    try:
        # Sans résolveur, trimesh ignore les textures : elles sont dans des fichiers à part.
        scene = trimesh.load_scene(io.BytesIO(contenu), file_type="obj", resolver=None)
        if scene.is_empty or not any(len(getattr(g, "faces", ())) for g in scene.geometry.values()):
            raise ModeleInvalide("Le fichier OBJ ne contient aucune face")
        return scene.export(file_type="glb")
    except ModeleInvalide:
        raise
    except Exception as erreur:
        raise ModeleInvalide("Le fichier OBJ est illisible") from erreur


def preparer(contenu: bytes, extension: str, sans_extension: Path) -> Path:
    """Écrit le modèle prêt à afficher et renvoie son chemin."""
    if extension == ".obj":
        contenu, extension = obj_vers_glb(contenu), ".glb"
    elif extension == ".glb" and contenu[:4] != b"glTF":
        raise ModeleInvalide("Le fichier n'est pas un GLB")
    elif extension == ".usdz" and not zipfile.is_zipfile(io.BytesIO(contenu)):
        raise ModeleInvalide("Le fichier n'est pas un USDZ")
    chemin = sans_extension.with_suffix(extension)
    chemin.write_bytes(contenu)
    return chemin
