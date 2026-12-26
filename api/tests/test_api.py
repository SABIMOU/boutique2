import io
import zipfile

import pytest
import trimesh

from app import create_app

JETON = {"Authorization": "Bearer secret"}
CUBE = trimesh.creation.box(extents=(1, 2, 3))


@pytest.fixture
def client(tmp_path):
    app = create_app({"SORTIE": tmp_path, "JETON": "secret", "ADRESSE_PUBLIQUE": "https://exemple.fr"})
    return app.test_client()


def envoyer(client, contenu, nom, entetes=JETON):
    return client.post("/upload", data={"file": (io.BytesIO(contenu), nom)}, headers=entetes)


def test_un_obj_devient_un_glb_de_memes_dimensions(client):
    reponse = envoyer(client, CUBE.export(file_type="obj").encode(), "cube.obj")
    assert reponse.status_code == 201
    chemin = reponse.json["model_url"].removeprefix("https://exemple.fr")
    glb = client.get(chemin).data
    assert glb[:4] == b"glTF"
    relu = trimesh.load_scene(io.BytesIO(glb), file_type="glb")
    assert sorted(relu.extents.round(3)) == [1, 2, 3]


def test_la_page_et_le_qr_code_sont_disponibles(client):
    donnees = envoyer(client, CUBE.export(file_type="glb"), "cube.glb").json
    page = client.get(donnees["viewer_url"].removeprefix("https://exemple.fr"))
    assert "model-viewer" in page.text
    assert client.get(donnees["qr_code_url"].removeprefix("https://exemple.fr")).data.startswith(b"\x89PNG")


def test_un_usdz_est_conserve(client):
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("scene.usdc", b"x")
    assert envoyer(client, archive.getvalue(), "scene.usdz").json["model_url"].endswith(".usdz")


def test_le_jeton_est_exige(client, tmp_path):
    for entetes in ({}, {"Authorization": "Bearer faux"}):
        assert envoyer(client, CUBE.export(file_type="glb"), "cube.glb", entetes).status_code == 401
    ouvert = create_app({"SORTIE": tmp_path, "JETON": ""}).test_client()
    assert envoyer(ouvert, b"", "cube.glb", {}).status_code == 503


@pytest.mark.parametrize(("contenu", "nom", "code"), [
    (b"rien", "cube.glb", 422),
    (b"rien", "cube.usdz", 422),
    (b"# vide", "cube.obj", 422),
    (b"rien", "cube.php", 415),
])
def test_les_fichiers_invalides_sont_refuses(client, tmp_path, contenu, nom, code):
    assert envoyer(client, contenu, nom).status_code == code
    assert list(tmp_path.iterdir()) == []


def test_on_ne_sort_pas_du_dossier(client):
    assert client.get("/output/../app.py").status_code == 404
    assert client.get("/output/..%2Fapp.py").status_code == 404
    assert client.post("/upload", headers=JETON).status_code == 400
