from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
import os

app = FastAPI()

BASE_UPLOAD_FOLDER = "uploads"
os.makedirs(BASE_UPLOAD_FOLDER, exist_ok=True)

templates = Jinja2Templates(directory="templates")

# simple user database
users = {
    "alice": "password123",
    "bob": "secret456",
    "admin": "adminpass"
}


def get_user_folder(username):
    folder = os.path.join(BASE_UPLOAD_FOLDER, username)
    os.makedirs(folder, exist_ok=True)
    return folder


@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    if username in users and users[username] == password:
        response = RedirectResponse("/dashboard", status_code=302)
        response.set_cookie("user", username)
        return response
    return {"error": "invalid login"}


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    user = request.cookies.get("user")

    if not user:
        return RedirectResponse("/")

    folder = get_user_folder(user)

    files = os.listdir(folder)

    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "files": files, "user": user}
    )


@app.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    user = request.cookies.get("user")

    if not user:
        return RedirectResponse("/")

    folder = get_user_folder(user)

    filepath = os.path.join(folder, file.filename)

    with open(filepath, "wb") as f:
        f.write(await file.read())

    return RedirectResponse("/dashboard", status_code=302)


@app.get("/download/{filename}")
def download_file(request: Request, filename: str):
    user = request.cookies.get("user")

    if not user:
        return RedirectResponse("/")

    folder = get_user_folder(user)

    filepath = os.path.join(folder, filename)

    if not os.path.exists(filepath):
        return {"error": "file not found"}

    return FileResponse(filepath, filename=filename)