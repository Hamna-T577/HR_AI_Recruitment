from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.candidate import router
from app.api.auth import router as auth_router
from starlette.middleware.sessions import SessionMiddleware

# Create FastAPI app
app = FastAPI()


app.add_middleware(

    SessionMiddleware,

    secret_key="my_secret_key"

)

# Include API routers
app.include_router(router)

app.include_router(auth_router)


# Serve static files
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# Templates folder
templates = Jinja2Templates(
    directory="app/templates"
)


# Login Page
@app.get("/")
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )

@app.get("/login")
async def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )
# Register Page
@app.get("/register")
async def register_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )





# Chat Page




from fastapi.responses import RedirectResponse
from app.services import candidate_service

@app.get("/chat")
async def chat_page(request: Request):

    if "user_email" not in request.session:
        return RedirectResponse("/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="candidate_chat.html"
    )