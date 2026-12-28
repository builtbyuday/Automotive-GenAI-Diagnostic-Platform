"""Adapters activated only by explicit deployment settings."""
import os
import re
from functools import lru_cache


@lru_cache(maxsize=1)
def keys(url):
    import jwt
    if not url.startswith("https://"):
        raise ValueError("Configure a trusted HTTPS JWKS endpoint")
    return jwt.PyJWKClient(url)


def principal(header):
    if not header.startswith("Bearer "):
        return None
    try:
        import jwt
        token=header[7:]
        key=keys(os.environ["OIDC_JWKS"]).get_signing_key_from_jwt(token).key
        claims=jwt.decode(token,key,algorithms=["RS256"],issuer=os.environ["OIDC_ISSUER"],
            audience=os.environ["OIDC_AUDIENCE"],options={"require":["exp","iat","iss","aud","sub"]})
        project=claims["autodiag_project"]
        if not re.fullmatch(r"[\w.-]{1,64}",project):
            return None
        roles=set(claims["realm_access"]["roles"])
        role=next(r for r in ("reviewer","engineer","viewer") if "autodiag-"+r in roles)
        return dict(project=project,user=claims["sub"],role=role)
    except Exception:
        return None


class PgStore:
    """Fixed application statements only. Data always passed as bound parameters."""
    def __init__(self,url):
        import psycopg
        from psycopg.rows import dict_row
        self.db=psycopg.connect(url,row_factory=dict_row,connect_timeout=6)
        self.row_factory=None

    def execute(self,sql,args=()):
        if sql.startswith("CREATE TABLE"):
            sql=sql[:-1]+", rowid BIGSERIAL)"
        return self.db.execute(sql.replace("?","%s"),args)

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self,kind,err,tb):
        self.db.rollback() if kind else self.db.commit()


def chroma_similarity(docs,vector,encode):
    import chromadb
    import uuid
    client=chromadb.EphemeralClient()
    name="history-"+uuid.uuid4().hex
    col=client.create_collection(name,embedding_function=None)
    try:
        col.add(ids=[d["id"] for d in docs],embeddings=[encode(d["symptom"]) for d in docs])
        result=col.query(query_embeddings=[vector],n_results=len(docs),include=["distances"])
        return {key:1-float(distance)/2 for key,distance in zip(result["ids"][0],result["distances"][0])}
    finally:
        client.delete_collection(name)


def graph_edges(vehicle,triples):
    from neo4j import GraphDatabase
    auth=(os.environ["NEO4J_USER"],os.environ["NEO4J_PASSWORD"])
    with GraphDatabase.driver(os.environ["NEO4J_URI"],auth=auth) as driver:
        with driver.session() as session:
            def tx(t):
                t.run("""UNWIND $edges AS e
                   MERGE (a:AutoDiagFixture {vehicle:$vehicle,code:e[0]})
                   MERGE (b:AutoDiagFixture {vehicle:$vehicle,code:e[2]})
                   MERGE (a)-[:AD_REL {kind:e[1]}]->(b)""",edges=triples,vehicle=vehicle).consume()
                found=t.run("""MATCH (a:AutoDiagFixture {vehicle:$vehicle})-[r:AD_REL]->(b:AutoDiagFixture {vehicle:$vehicle})
                  RETURN a.code AS src,r.kind AS rel,b.code AS dst""",vehicle=vehicle)
                rows={(r["src"],r["rel"],r["dst"]) for r in found}
                if not set(triples)<=rows:
                    raise ValueError("Incomplete dependency snapshot")
                return [r for r in triples if r in rows]
            return session.execute_write(tx)


@lru_cache(maxsize=1)
def neural_models():
    from sentence_transformers import SentenceTransformer,CrossEncoder
    # Require local, operator-provisioned models. No runtime downloads.
    from pathlib import Path
    paths=[os.environ[k] for k in ("AD_ENCODER_DIR","AD_RERANK_DIR")]
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        raise ValueError("Both local model directories are required")
    return (SentenceTransformer(paths[0],local_files_only=True,trust_remote_code=False),
            CrossEncoder(paths[1],local_files_only=True,trust_remote_code=False))


def neural(text,other):
    embedder,ranker=neural_models()
    if other is None:
        return embedder.encode(text,normalize_embeddings=True).tolist()
    import torch
    return float(ranker.predict([(text,other)],activation_fn=torch.nn.Sigmoid())[0])
