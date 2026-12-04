import os
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sl.pipeline import generate, WORDS, PHRASES

BASE=os.path.dirname(__file__)
app=FastAPI(title="Sign language POC")
app.mount("/static",StaticFiles(directory=os.path.join(BASE,"static")),name="static")
templates=Jinja2Templates(directory=os.path.join(BASE,"templates"))
VOCAB=sorted(set(WORDS.values())|set(PHRASES.values()))

@app.get("/",response_class=HTMLResponse)
def index(request:Request):
    return templates.TemplateResponse(request,"index.html",{"text":"Hello. Thank you for your help. Can you tell me where the hospital is?","plan":None,"video":None,"vocab":VOCAB})

@app.post("/generate",response_class=HTMLResponse)
def gen(request:Request,text:str=Form(...)):
    plan,video,dur=generate(text,os.path.join(BASE,"static","out"))
    gaps=[p for p in plan if p["status"]=="gap"]
    return templates.TemplateResponse(request,"index.html",{"text":text,"plan":plan,"video":video,"dur":round(dur,1),"gaps":gaps,"vocab":VOCAB})
