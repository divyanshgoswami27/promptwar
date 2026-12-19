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

    def search_for_planning(self,max_records=30,max_chars=18000):
        """Select balanced evidence across sources; avoids query-term filtering away journal prose."""
        if not self.records:return []
        groups={}
        for record in self.records:
            groups.setdefault(record.get("source","unknown"),[]).append(record)
        selected=[]
        depth=0
        while len(selected)<max_records:
            added=False
            for source_records in groups.values():
                if depth<len(source_records) and len(selected)<max_records:
                    selected.append(source_records[depth]); added=True
            if not added:break
            depth+=1
        result=[]; used=0
        for record in selected:
            remaining=max_chars-used
            if remaining<=0:break
            snippet=record.get("text","")[:remaining]
            if not snippet.strip():continue
            bounded=dict(record)
            bounded["text"]=snippet
            result.append((bounded,1.0))
            used+=len(snippet)
        return result
