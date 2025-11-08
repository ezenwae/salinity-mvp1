from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from jinja2 import Environment, FileSystemLoader

from app.api.routes import router

app = FastAPI(title="Salinity MVP (commented)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

app.include_router(router)

env = Environment(loader=FileSystemLoader("app/ui/templates"))

@app.get("/", response_class=HTMLResponse)
def home():
    tpl = env.get_template("index.html")
    return tpl.render()
