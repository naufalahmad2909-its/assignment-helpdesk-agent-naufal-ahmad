"""FastAPI dengan lifespan index, input validation, dan error terstruktur."""
from contextlib import asynccontextmanager
import asyncio
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from dotenv import load_dotenv
from app import rag, router

load_dotenv()

@asynccontextmanager
async def lifespan(app):
    await asyncio.to_thread(rag.build_index)
    yield

app=FastAPI(title="IT Helpdesk Assistant",lifespan=lifespan)

class AskRequest(BaseModel):
    query: str=Field(min_length=1,max_length=2000)
    @field_validator("query")
    @classmethod
    def nonblank(cls,value):
        if not value.strip():
            raise ValueError("Query tidak boleh kosong.")
        return value.strip()

class AskResponse(BaseModel):
    status:str
    intent:str
    data:str

@app.exception_handler(RequestValidationError)
async def validation_error(request,error):
    return JSONResponse(status_code=422,content={"status":"error","intent":"unknown","data":"Input harus berisi query berupa teks 1-2000 karakter, tidak kosong."})

@app.get("/health")
async def health():
    return {"status":"ok","index_vectors":rag.build_index().ntotal}

@app.post("/ask",response_model=AskResponse)
async def ask(request:AskRequest):
    try:
        return await router.handle_query(request.query)
    except Exception:
        return JSONResponse(status_code=503,content={"status":"error","intent":"unknown","data":"Layanan belum dapat memproses permintaan. Periksa konfigurasi, koneksi, atau kuota layanan; coba kembali."})
