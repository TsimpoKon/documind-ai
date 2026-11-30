import pymupdf

def extract(data):
    chunks=[]
    with pymupdf.open(stream=data,filetype="pdf") as doc:
        if doc.is_encrypted or len(doc)>100:
            raise ValueError("PDF must be unencrypted and at most 100 pages")
        for i,page in enumerate(doc):
            text=" ".join(page.get_text().split())
            for start in range(0,len(text),900):
                chunk=text[start:start+1100]
                if chunk.strip():
                    chunks.append((i+1,chunk))
                if len(chunks)>500:
                    raise ValueError("Document has too much text")
        if not chunks:
            raise ValueError("No extractable text; scanned PDFs are unsupported")
        return len(doc),chunks
