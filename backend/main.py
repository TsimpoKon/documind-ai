import re, time
from pathlib import Path
import numpy as np
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Request
from pydantic import BaseModel, Field
from db import connect
from security import hash_password,verify,token,identity
from documents import extract
from ai import embed,answer,MODE

app=FastAPI(title="DocuMind AI")
attempts={}
class Credentials(BaseModel):
    email:str=Field(max_length=254)
    password:str=Field(min_length=12,max_length=128)
class Question(BaseModel):
    question:str=Field(min_length=1,max_length=1000)

@app.get("/health")
def health(): return {"status":"ok","mode":MODE}

@app.post("/auth/{action}")
def auth(action:str,c:Credentials,request:Request):
    now=time.monotonic()
    for k in list(attempts):
        if attempts[k][1]<now: del attempts[k]
    key=request.client.host if request.client else "unknown"
    n,until=attempts.get(key,(0,now+60))
    if n>=20 or len(attempts)>10000: raise HTTPException(429,"Try again later")
    attempts[key]=(n+1,until)
    email=c.email.lower().strip()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email): raise HTTPException(400,"Invalid email")
    with connect() as db:
        if action=="register":
            u=db.execute("INSERT INTO users(email,password_hash) VALUES(%s,%s) ON CONFLICT DO NOTHING RETURNING id,email",(email,hash_password(c.password))).fetchone()
            if not u: raise HTTPException(409,"Account exists")
        elif action=="login":
            u=db.execute("SELECT * FROM users WHERE email=%s",(email,)).fetchone()
            if not u or not verify(c.password,u["password_hash"]): raise HTTPException(401,"Invalid credentials")
        else: raise HTTPException(404)
    return {"token":token(u["id"]),"email":email}

@app.get("/documents")
def documents(uid:int=Depends(identity)):
    with connect() as db: return db.execute("SELECT id,name,page_count,created_at FROM documents WHERE user_id=%s ORDER BY id DESC",(uid,)).fetchall()

@app.post("/documents",status_code=201)
def upload(file:UploadFile=File(...),uid:int=Depends(identity)):
    data=file.file.read(10*1024*1024+1)
    if len(data)>10*1024*1024 or not data.startswith(b"%PDF-"): raise HTTPException(400,"PDF required, maximum 10 MB")
    try: pages,chunks=extract(data)
    except Exception: raise HTTPException(400,"Invalid, encrypted, scanned or oversized PDF")
    vectors=embed([c[1] for c in chunks])
    with connect() as db:
        doc=db.execute("INSERT INTO documents(user_id,name,page_count) VALUES(%s,%s,%s) RETURNING id,name,page_count",(uid,Path(file.filename or "document.pdf").name[:200],pages)).fetchone()
        with db.cursor() as cur: cur.executemany("INSERT INTO chunks(document_id,page,content,embedding) VALUES(%s,%s,%s,%s)",[(doc["id"],p,t,np.array(v,dtype=np.float32)) for (p,t),v in zip(chunks,vectors)])
    return doc

@app.delete("/documents/{did}")
def delete(did:int,uid:int=Depends(identity)):
    with connect() as db:
        if not db.execute("DELETE FROM documents WHERE id=%s AND user_id=%s",(did,uid)).rowcount: raise HTTPException(404)
    return {"ok":True}

@app.post("/documents/{did}/ask")
def ask(did:int,q:Question,uid:int=Depends(identity)):
    with connect() as db:
        if not db.execute("SELECT 1 FROM documents WHERE id=%s AND user_id=%s",(did,uid)).fetchone(): raise HTTPException(404)
        vector=np.array(embed([q.question])[0],dtype=np.float32)
        sources=db.execute("SELECT page,content,1-(embedding <=> %s) AS score FROM chunks WHERE document_id=%s ORDER BY embedding <=> %s LIMIT 4",(vector,did,vector)).fetchall()
    sources=[s for s in sources if s["score"] is not None and s["score"]>(0.01 if MODE=="offline" else 0.2)]
    return {"answer":answer(q.question,sources),"sources":sources,"mode":MODE}
