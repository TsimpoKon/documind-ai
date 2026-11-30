import pymupdf
import numpy as np
from documents import extract
from ai import embed,answer
from security import hash_password,verify

def test_pdf():
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((72,72),"Project budget is 5000 euros.")
        pages,chunks=extract(doc.tobytes())
    assert pages==1 and chunks[0][0]==1 and "5000" in chunks[0][1]

def test_offline_vectors():
    a,b=embed(["budget budget","budget"])
    assert len(a)==1536 and np.dot(a,b)>0.99
    assert "5000" in answer("budget",[{"page":1,"content":"Budget 5000"}])

def test_password():
    h=hash_password("test-password")
    assert verify("test-password",h) and not verify("wrong",h)
