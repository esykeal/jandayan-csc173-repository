from fastapi import FastAPI

from browser.browser_api import router as api_router
from browser.browser_routes import mount_website


app = FastAPI()
mount_website(app)
app.include_router(api_router)
