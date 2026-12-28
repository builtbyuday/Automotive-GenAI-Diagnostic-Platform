"""CPU MiniLM inference with pre-downloaded ONNX weights."""
from functools import lru_cache
from pathlib import Path
import os
import math


@lru_cache(maxsize=2)
def load(name):
    from tokenizers import Tokenizer
    import onnxruntime as ort
    root=Path(os.environ["AD_ONNX_DIR"])
    tokenizer=Tokenizer.from_file(str(root/(name+".json")))
    tokenizer.enable_truncation(max_length=256)
    options=ort.SessionOptions()
    options.intra_op_num_threads=2
    session=ort.InferenceSession(str(root/(name+".onnx")),sess_options=options,providers=["CPUExecutionProvider"])
    return tokenizer,session


def infer(text,other=None):
    import numpy as np
    tokenizer,session=load("sentence-transformers" if other is None else "cross-encoder")
    seq=tokenizer.encode(text,other)
    args={k:np.asarray([v],dtype=np.int64) for k,v in
          [("input_ids",seq.ids),("attention_mask",seq.attention_mask),("token_type_ids",seq.type_ids)]}
    result=session.run(None,args)[0][0]
    if other is not None:
        return 1/(1+math.exp(-float(result[0])))
    x=np.average(result,axis=0,weights=seq.attention_mask)
    return (x/max(float(np.linalg.norm(x)),1e-12)).tolist()
