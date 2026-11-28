from pathlib import Path

from fastapi.testclient import TestClient

from cut_in_control.main import create_app


def test_api_only_health_and_readiness() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.get("/readyz").json() == {"status": "ready"}
        assert client.get("/").status_code == 404


def test_serves_web_build_without_capturing_unknown_api_routes(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<title>Cut In</title>", encoding="utf-8")
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "index-example.js").write_text("export {};", encoding="utf-8")

    with TestClient(create_app(tmp_path)) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 200
        index = client.get("/")
        assert index.text == "<title>Cut In</title>"
        assert index.headers["cache-control"] == "no-cache"
        assert client.get("/assets/index-example.js").text == "export {};"
        assert client.get("/assets/absent.js").status_code == 404
        assert client.get("/api/absent").status_code == 404


def test_missing_web_build_fails_readiness(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path)) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 503
        assert client.get("/").status_code == 503


def test_html_without_bundled_assets_is_unavailable(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<title>Cut In</title>", encoding="utf-8")
    (tmp_path / "assets").mkdir()
    with TestClient(create_app(tmp_path)) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 503
        assert client.get("/").status_code == 503
