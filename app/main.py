# -*- coding: utf-8 -*-
"""FastAPI 入口（第 2 周加）：上传 CSV → 生成报告。"""
from __future__ import annotations

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import os
import tempfile

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse

from .pipeline import generate_report

app = FastAPI(title="Report Copilot", version="0.2")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate")
async def generate(file: UploadFile = File(...), provider: str = "mock"):
    raw = await file.read()
    with tempfile.NamedTemporaryFile("wb", suffix=".csv", delete=False) as tmp:
        tmp.write(raw)
        path = tmp.name
    try:
        res = generate_report(path, provider=provider)
    finally:
        os.unlink(path)
    return JSONResponse({
        "report": res["report"],
        "number_accuracy": res["numbers"]["number_accuracy"],
        "section_coverage": res["sections"]["coverage"],
        "elapsed_s": res["elapsed_s"],
    })


@app.get("/", response_class=HTMLResponse)
def index():
    return """<html><body>
    <h2>Report Copilot</h2>
    <form action="/generate" enctype="multipart/form-data" method="post">
      <input type="file" name="file"><button>生成报告</button>
    </form>
    </body></html>"""