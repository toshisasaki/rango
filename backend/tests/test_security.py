from pathlib import Path

from app.main import resolve_spa_file


def test_resolve_spa_file_prevents_path_traversal(tmp_path: Path):
    static_root = tmp_path / "static"
    static_root.mkdir()
    index_file = static_root / "index.html"
    index_file.write_text("<html>SPA</html>")
    manifest = static_root / "manifest.webmanifest"
    manifest.write_text("{}")

    secret_file = tmp_path / "secret.txt"
    secret_file.write_text("TOP_SECRET")

    # Valid asset inside static_root
    assert resolve_spa_file(static_root, "manifest.webmanifest") == manifest

    # Traversal attempts must fall back to index.html, never return secret_file
    assert resolve_spa_file(static_root, "../secret.txt") == index_file
    assert resolve_spa_file(static_root, "/../secret.txt") == index_file
    assert resolve_spa_file(static_root, str(secret_file)) == index_file
    assert resolve_spa_file(static_root, "/etc/passwd") == index_file


def test_unknown_api_route_returns_404(client):
    res = client.get("/api/does-not-exist")
    assert res.status_code == 404
