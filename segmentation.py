"""Data loading, k-means clustering and segment descriptions."""
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from data_generator import COLUMNS

AGE, INCOME, SPEND, FREQ, BASKET, ONLINE, RECENCY = COLUMNS


def load(source, name=""):
    df = pd.read_csv(source) if name.lower().endswith(".csv") else pd.read_excel(source)
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Add these columns to the file: {', '.join(missing)}")
    df[COLUMNS] = df[COLUMNS].apply(pd.to_numeric, errors="coerce")
    df = df.dropna(subset=COLUMNS).reset_index(drop=True)
    if len(df) < 20:
        raise ValueError("The file needs at least 20 complete customer rows.")
    return df


def _model(k):
    return KMeans(n_clusters=k, n_init=10, random_state=42)


def evaluate_k(df, features, ks=range(2, 11)):
    x = StandardScaler().fit_transform(df[features])
    rows = []
    for k in ks:
        model = _model(k).fit(x)
        rows.append((k, model.inertia_, silhouette_score(x, model.labels_)))
    return pd.DataFrame(rows, columns=["k", "Inertia", "Silhouette"])


def _describe(row, overall):
    def level(col, high, mid, low):
        ratio = row[col] / overall[col] if overall[col] else 1
        return high if ratio > 1.2 else low if ratio < 0.8 else mid
    age = level(AGE, "Mature", "Mid-age", "Young")
    income = level(INCOME, "high-income", "mid-income", "budget")
    habit = level(SPEND, "big spenders", "steady shoppers", "careful buyers")
    return f"{age} {income} {habit}"


def _action(row, overall):
    if row[RECENCY] > overall[RECENCY] * 1.2:
        return "Send a win-back offer with a clear expiry date."
    if row[SPEND] > overall[SPEND] * 1.2:
        return "Reward loyalty with early access and member perks."
    if row[ONLINE] > overall[ONLINE] * 1.2:
        return "Promote app-only bundles and free delivery."
    return "Offer value bundles to raise basket size."


def segment(df, features, k):
    x = StandardScaler().fit_transform(df[features])
    out = df.copy()
    out["Cluster"] = _model(k).fit_predict(x)
    points = PCA(n_components=2, random_state=42).fit_transform(x)
    out["Map X"], out["Map Y"] = points[:, 0], points[:, 1]
    profile = out.groupby("Cluster")[COLUMNS].mean()
    overall = out[COLUMNS].mean()
    names = {i: f"{i + 1}. {_describe(r, overall)}" for i, r in profile.iterrows()}
    out["Segment"] = out["Cluster"].map(names)
    summary = profile.round(1)
    summary.insert(0, "Customers", out["Cluster"].value_counts().sort_index())
    summary.insert(0, "Segment", summary.index.map(names))
    summary["Suggested action"] = [_action(r, overall) for _, r in profile.iterrows()]
    return out, summary.reset_index(drop=True)
