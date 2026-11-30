import httpx,pymupdf
base="http://localhost:8080/api"
def register(email):
    r=httpx.post(base+"/auth/register",json={"email":email,"password":"Integration-password-123"})
    r.raise_for_status()
    return {"Authorization":"Bearer "+r.json()["token"]}
a=register("integration-a@example.com")
b=register("integration-b@example.com")
with pymupdf.open() as doc:
    page=doc.new_page()
    page.insert_text((72,72),"The project budget is 5000 euros.")
    pdf=doc.tobytes()
r=httpx.post(base+"/documents",headers=a,files={"file":("budget.pdf",pdf,"application/pdf")})
assert r.status_code==201,r.text
did=r.json()["id"]
assert httpx.get(base+"/documents",headers=b).json()==[]
assert httpx.post(f"{base}/documents/{did}/ask",headers=b,json={"question":"budget"}).status_code==404
assert httpx.delete(f"{base}/documents/{did}",headers=b).status_code==404
r=httpx.post(f"{base}/documents/{did}/ask",headers=a,json={"question":"budget"})
assert r.status_code==200,r.text
assert "5000" in r.json()["answer"] and r.json()["sources"][0]["page"]==1
assert httpx.delete(f"{base}/documents/{did}",headers=a).status_code==200
with open("../frontend/sample.pdf","wb") as f:f.write(pdf)
