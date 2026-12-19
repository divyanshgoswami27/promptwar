import math, re
import numpy as np
from core.embeddings import embed_query

class EvidenceIndex:
    def __init__(self,records,vectors,mode): self.records=records; self.vectors=vectors; self.mode=mode
    def search(self,query,k=6):
        if not self.records:return []
        if self.vectors is not None:
            vec,mode=embed_query(query)
            if vec:
                try:
                    sims=np.dot(np.asarray(self.vectors),np.asarray(vec[0]))/(np.linalg.norm(self.vectors,axis=1)*np.linalg.norm(vec[0])+1e-9)
                    inds=np.argsort(sims)[::-1][:k]
                    return [(self.records[i],float(sims[i])) for i in inds if sims[i]>0]
                except (ValueError, IndexError): pass
        terms=set(re.findall(r"\w+",query.lower()))
        ranked=[]
        for r in self.records:
            words=set(re.findall(r"\w+",r["text"].lower())); score=len(terms&words)/(math.sqrt(len(terms)*len(words))+1e-9)
            if score: ranked.append((r,score))
        return sorted(ranked,key=lambda x:x[1],reverse=True)[:k]
