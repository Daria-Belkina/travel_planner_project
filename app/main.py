from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.exceptions import AccessError
from routes.auth import router as auth_router
from routes.trips import router as trips_router
from routes.places import router as places_router
from routes.admin import router as admin_router
from routes.etl import router as etl_router


app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.exception_handler(AccessError)
def access_exception_handler(request: Request, exc: AccessError):
    if (
        exc.status_code == 401
        and "text/html" in request.headers.get("accept", "")
    ):
        return RedirectResponse("/login", status_code=302)

    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message}
    )


app.include_router(auth_router)
app.include_router(trips_router)
app.include_router(places_router)
app.include_router(admin_router)
app.include_router(etl_router)