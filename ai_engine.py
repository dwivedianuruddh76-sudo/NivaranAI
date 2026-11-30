import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans
import numpy as np

STOPWORDS = set(
    """
    a an the and or but if then else for of at by in on to from with as is are
    was were be been being have has had do does did will would could should may
    might must shall can need i you he she it we they them their his her its our
    your my me him us this that these those there here what who whom where when
    why how all any both each few more most other some such no nor not only own
    same so than too very just now also into about over under again once during
    before after above below between through further hence
    hai ho the ka ki ke ko ne se par pe parat main tum aap hum ye wo woh kya
    kab kahan kaise kyun kiski kisko kiske kisne jisme jo joise jaise
    """.split()
)


def preprocess_text(text):
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-zA-Z\u0900-\u097f\s]", " ", text)
    tokens = [t for t in text.split() if t and t not in STOPWORDS]
    return " ".join(tokens)


def build_corpus(df):
    df = df.copy()
    df["_clean"] = (df["title"].fillna("") + " " + df["description"].fillna("")).apply(preprocess_text)
    return df


def vectorize(texts):
    vectorizer = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=1)
    matrix = vectorizer.fit_transform(texts)
    return vectorizer, matrix


def find_similar(query_text, df, threshold=0.30, top_n=10):
    df = build_corpus(df)
    texts = df["_clean"].tolist()
    if not any(texts):
        return df.head(0)
    vectorizer, matrix = vectorize(texts)
    q_vec = vectorizer.transform([preprocess_text(query_text)])
    sims = cosine_similarity(q_vec, matrix).flatten()
    df = df.assign(similarity=sims)
    result = df[df["similarity"] >= threshold].sort_values("similarity", ascending=False).head(top_n)
    return result


def cluster_root_causes(df, n_clusters=5):
    df = build_corpus(df)
    texts = df["_clean"].tolist()
    if len(texts) < 2 or not any(texts):
        df["root_cluster"] = -1
        return df, {}
    vectorizer, matrix = vectorize(texts)
    n_clusters = min(n_clusters, len(texts))
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(matrix)
    df = df.assign(root_cluster=labels)
    cluster_info = {}
    feature_names = np.array(vectorizer.get_feature_names_out())
    order_centroids = kmeans.cluster_centers_.argsort()[:, ::-1]
    for i in range(n_clusters):
        top_terms = feature_names[order_centroids[i, :6]]
        cluster_info[i] = {
            "label": ", ".join(top_terms),
            "count": int((labels == i).sum()),
        }
    return df, cluster_info