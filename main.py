from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
import os

app = FastAPI()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

templates = Jinja2Templates(directory="templates")

users = {
    "admin": "password123"
}

sessions = {}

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

    files = os.listdir(UPLOAD_FOLDER)

    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "files": files, "user": user}
    )

@app.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    user = request.cookies.get("user")

    if not user:
        return RedirectResponse("/")

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(filepath, "wb") as f:
        f.write(await file.read())

    return RedirectResponse("/dashboard", status_code=302)

@app.get("/download/{filename}")
def download_file(request: Request, filename: str):
    user = request.cookies.get("user")

    if not user:
        return RedirectResponse("/")

    filepath = os.path.join(UPLOAD_FOLDER, filename)

    return FileResponse(filepath, filename=filename)