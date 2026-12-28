"""Train two tiny attention encoders. Only the optional rebuild needs NumPy."""
import json
import re
from pathlib import Path
import numpy as np

root=Path(__file__).parent/"data/intelligence"
groups=list(json.loads((root/"training.json").read_text()).values())
def words(s):
    return re.findall("[a-z0-9]+",s.lower())
vocab=sorted(set(w for g in groups for t in g for w in words(t)))
rng=np.random.default_rng(42)
d=16

def train(pair):
    docs=[]
    for i,g in enumerate(groups):
        for j,t in enumerate(g):
            if pair:
                for k in [i,i,(i+j%4+1)%5,(i+(j+2)%4+1)%5]:
                    u=groups[k][rng.integers(10)]
                    docs.append((words(t)+["sep"]+words(u),int(i==k)))
            else:
                docs.append((words(t),i))
    if pair:
        for _ in range(1800):
            i=int(rng.integers(5))
            j=i if rng.random()<.5 else (i+int(rng.integers(1,5)))%5
            def phrase(g):
                ts=words(groups[g][rng.integers(10)])
                if rng.random()<.6:
                    ts+=words(groups[g][rng.integers(10)])
                return [t for t in ts if rng.random()>.15] or ts
            docs.append((phrase(i)+["sep"]+phrase(j),int(i==j)))
    voc=vocab+["sep"]
    n=max(len(s) for s,_ in docs)
    idx=np.array([[voc.index(w) for w in s]+[len(voc)]*(n-len(s)) for s,_ in docs])
    mask=(idx!=len(voc))[:,:,None]
    pool=mask/mask.sum(1,keepdims=True)
    labels=np.eye(2 if pair else len(groups))[[y for _,y in docs]]
    def mat(m=d,k=d):
        return rng.normal(0,.22,(m,k))
    p=dict(E=mat(len(voc)+1),Q=mat(),K=mat(),V=mat(),W=mat(),B=mat(1),H=mat(d,labels.shape[1]))
    m={k:0 for k in p}
    v=m.copy()
    whole=idx,pool,mask,labels
    for it in range(1,701 if pair else 161):
        if pair:
            selection=rng.integers(len(docs),size=48)
            idx,pool,mask,labels=[t[selection] for t in whole]
        x=p["E"][idx]
        q,k,val=[x@p[z] for z in "QKV"]
        logits=(q@k.transpose(0,2,1))/4-1e6*(~mask.transpose(0,2,1))
        att=np.exp(logits-logits.max(-1,keepdims=True))
        att/=att.sum(-1,keepdims=True)
        h=x+att@val
        z=np.tanh(h@p["W"]+p["B"])
        emb=(pool*(z+h)).sum(1)
        log=emb@p["H"]
        prob=np.exp(log-log.max(1,keepdims=True))
        prob/=prob.sum(1,keepdims=True)
        delta=(prob-labels)/len(idx)
        grad={"H":emb.T@delta}
        de=(delta@p["H"].T)[:,None,:]*pool
        dz=de*(1-z*z)
        grad["B"]=dz.sum((0,1))[None,:]
        grad["W"]=h.reshape(-1,d).T@dz.reshape(-1,d)
        dh=de+dz@p["W"].T
        da=dh@val.transpose(0,2,1)
        dl=att*(da-(att*da).sum(-1,keepdims=True))/4
        dx=dh.copy()
        for name,a in zip("QKV",[dl@k,dl.transpose(0,2,1)@q,att.transpose(0,2,1)@dh]):
            grad[name]=x.reshape(-1,d).T@a.reshape(-1,d)
            dx+=a@p[name].T
        grad["E"]=np.zeros_like(p["E"])
        np.add.at(grad["E"],idx,dx)
        for name,g in grad.items():
            m[name]=.9*m[name]+.1*g
            v[name]=.999*v[name]+.001*g*g
            p[name]-=.016*(m[name]/(1-.9**it))/(np.sqrt(v[name]/(1-.999**it))+1e-8)
    print("pair" if pair else "encoder","last batch training accuracy",np.mean(prob.argmax(1)==labels.argmax(1)))
    return dict(vocab=voc,**{k:a.round(7).tolist() for k,a in p.items()})

if __name__=="__main__":
    (root/"weights.json").write_text(json.dumps({"encoder":train(False),"pair":train(True)}))
