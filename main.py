from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import pandas as pd
import os

app = FastAPI()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.get("/")
def home():
    return {"message": "Excel upload server running"}

@app.post("/upload")
async def upload_excel(file: UploadFile = File(...)):
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(filepath, "wb") as f:
        f.write(await file.read())

    return {"filename": file.filename, "status": "uploaded"}

@app.get("/read/{filename}")
def read_file(filename: str):
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    if filename.endswith(".csv"):
        df = pd.read_csv(filepath)
    else:
        df = pd.read_excel(filepath)

    df = df.where(pd.notnull(df), None)

    return df.head().to_dict(orient="records")

@app.get("/download/{filename}")
def download_file(filename: str):
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(filepath):
        return {"error": "File not found"}

    return FileResponse(
        path=filepath,
        filename=filename,
        media_type="application/octet-stream"
    )