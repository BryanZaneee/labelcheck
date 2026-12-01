from fastapi.testclient import TestClient

import db
from main import app
from readers.fake import expectations

client = TestClient(app)


def test_every_bundled_image_is_available_without_seeding() -> None:
    for filename in expectations():
        response = client.get(f"/api/images/{filename}")
        assert response.status_code == 200, filename
        assert response.headers["content-type"].startswith("image/")
        assert len(response.content) > 100


def test_uploaded_image_takes_precedence() -> None:
    directory = db.data_dir() / "images"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "old-tom-pass.jpg").write_bytes(b"uploaded-image")
    assert client.get("/api/images/old-tom-pass.jpg").content == b"uploaded-image"


def test_missing_images_and_fixture_metadata_are_not_served() -> None:
    for name in ["missing.jpg", "applications.csv", "expectations.json", "..%5Cconfig.py"]:
        assert client.get(f"/api/images/{name}").status_code == 404
