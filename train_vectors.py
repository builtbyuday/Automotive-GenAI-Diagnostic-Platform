"""Optional rebuild of the compact latent semantic analysis vocabulary."""
import json
import re
from pathlib import Path
import numpy as np
base = Path(__file__).parent / "data/service"
groups = json.loads((base/"paraphrases.json").read_text())
docs = [" ".join(g) for g in groups] + [s for g in groups for s in g]
sets = [set(re.findall('[a-z0-9]+',s.lower())) for s in docs]
vocab = sorted(set.union(*sets))
x = np.array([[float(t in doc) for doc in sets] for t in vocab])
x[:,:len(groups)] *= 3
x *= np.log((1+len(docs))/(1+(x>0).sum(axis=1)))[:,None]
u,s,_ = np.linalg.svd(x,full_matrices=False)
emb = u[:,:6]*s[:6]
(base/"vectors.json").write_text(json.dumps(dict(zip(vocab,emb.round(7).tolist()))))
