"""HTTP entry point for the control API and the built browser workspace."""

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


def create_app(web_root: Path | None = None) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    def require_browser_build() -> None:
        if web_root is None:
            return
        assets = web_root / "assets"
        if (
            not (web_root / "index.html").is_file()
            or not assets.is_dir()
            or not any(asset.is_file() for asset in assets.iterdir())
        ):
            raise HTTPException(status_code=503, detail="Browser build unavailable")

    @app.get("/healthz")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz")
    def readiness() -> dict[str, str]:
        require_browser_build()
        return {"status": "ready"}

    if web_root is not None:
        assets = web_root / "assets"
        if assets.is_dir():
            app.mount("/assets", StaticFiles(directory=assets))

        @app.get("/", include_in_schema=False)
        def browser() -> FileResponse:
            require_browser_build()
            return FileResponse(web_root / "index.html", headers={"Cache-Control": "no-cache"})

    return app


def runtime_app() -> FastAPI:
    web_root = os.environ.get("CUT_IN_WEB_ROOT")
    return create_app(Path(web_root) if web_root else None)
