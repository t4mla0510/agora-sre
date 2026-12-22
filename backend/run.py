"""Backend entrypoint: FastAPI on Uvicorn."""

import uvicorn

from app import create_app
from app.config import Config
from app.services.report.export import pdf_renderer_available
from app.utils.logger import get_logger

app = create_app()

if __name__ == "__main__":
    # Report missing settings up front; features that do not need them keep working.
    for problem in Config.validate():
        get_logger(__name__).error("Configuration problem: %s", problem)
    if not pdf_renderer_available():
        get_logger(__name__).error(
            "Configuration problem: Chromium is not installed, so PDF export is skipped. Run `uv run playwright install chromium`."
        )
    uvicorn.run(app, host="0.0.0.0", port=5000, log_level="debug" if Config.DEBUG else "info")
