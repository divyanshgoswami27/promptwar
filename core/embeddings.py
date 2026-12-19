import os, requests

def embed_texts(texts):
    key=os.getenv("OPENAI_API_KEY"); model=os.getenv("EMBEDDING_MODEL","text-embedding-3-small")
    if key and texts:
        try:
            vectors=[]
            # Small batches bound request size and avoid sending an entire upload at once.
            for start in range(0,len(texts),64):
                resp=requests.post("https://api.openai.com/v1/embeddings",headers={"Authorization":f"Bearer {key}"},json={"model":model,"input":texts[start:start+64]},timeout=25)
                resp.raise_for_status(); data=resp.json()["data"]
                vectors.extend(x["embedding"] for x in sorted(data,key=lambda x:x["index"]))
            return vectors,"hosted embeddings"
        except Exception: pass
    return None,"lexical fallback (embeddings unavailable or not configured)"

def embed_query(text):
    return embed_texts([text])
