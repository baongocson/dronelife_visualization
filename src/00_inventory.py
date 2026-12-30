"""Read-only inventory. Run from the repository with python src/00_inventory.py."""
from collections import Counter
import json
from pathlib import Path
import random

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
RAW = DATA / "dronelife"


def table(name, key):
    frame = pd.read_csv(DATA / f"{name}.csv", keep_default_na=False)
    missing = frame.astype(str).apply(lambda s: s.str.strip().eq("").sum())
    print(name, frame.shape, "blank", missing[missing > 0].to_dict())
    assert not missing[key] and frame[key].is_unique, (name, key)
    return frame


def checkpoint(stage, categories):
    ids, metadata = [], 0
    with (RAW / f"raw_sanitized_{stage}.jsonl").open(encoding="utf-8-sig") as stream:
        for line in stream:
            entry = json.loads(line)
            if "post" in entry:
                post = entry["post"]
                ids.append(post["id"])
                if stage == "full":
                    assert set(post["categories"]) <= categories, post["id"]
            else:
                assert "_meta" in entry
                metadata += 1
    assert len(ids) == len(set(ids))
    print(stage, len(ids), "metadata", metadata)
    return set(ids)


def main():
    c = table("dronelife/dronelife_categories", "category_id")
    raw = table("dronelife/dronelife_articles", "post_id")
    source = table("dronelife/dronelife_metrics", "metric_id")
    requests = table("dronelife/crawl_log", "log_id")
    print(requests.groupby(["http_status", "status"]).size())
    a = table("clean/articles_clean", "post_id")
    m = table("clean/metrics_clean", "metric_id")
    review = table("clean/review_50", "post_id")
    assert set(review.post_id) <= set(a.post_id)
    assert set(review.loc[review.review_type == "metric", "metric_id"]) <= set(m.metric_id)
    print(review.review_type.value_counts())
    categories = set(c.category_id)
    cat_json = json.loads((RAW / "raw_categories.json").read_text(encoding="utf-8-sig"))
    assert {int(x) for x in cat_json} == categories
    assert set(c.parent_id) <= categories | {0}
    full = checkpoint("full", categories)
    trial = checkpoint("trial", categories)
    print("trial in full", len(full & trial))
    assert set(a.post_id) == full == set(raw.post_id)
    assert a.url.is_unique and raw.url.is_unique
    assert raw.set_index("post_id").url.sort_index().equals(a.set_index("post_id").url.sort_index())
    assert set(source.post_id) == set(m.post_id) <= full
    ids = m.source_metric_ids.str.split(" | ", regex=False)
    assert ids.str.len().eq(m.source_count).all()
    links = m.assign(original=ids).explode("original")
    assert Counter(links.original) == Counter(source.metric_id)
    assert links.original.map(source.set_index("metric_id").post_id).eq(links.post_id).all()
    print("articles with metrics", m.post_id.nunique())
    sample = random.Random(2026).sample(raw.post_id.tolist(), 20)
    print("20 sampled articles, source metrics", source.post_id.isin(sample).sum())
    dates = pd.to_datetime(a.published_date_utc, utc=True)
    assert dates.dt.year.eq(a.published_year).all() and dates.dt.month.eq(a.published_month).all()
    print(dates.min(), dates.max())
    print(a.groupby("published_year").published_month.agg(["size", "nunique"]))
    print(a.filter(regex="^is_|needs_review|domain_missing").sum())
    l, r, u = a.is_delivery_cargo.eq(1), a.is_road_traffic, a.is_traffic_utm.eq(1)
    print("union, LR, LU, RU, LRU", (l|r|u).sum(), (l&r).sum(), (l&u).sum(),
          (r&u).sum(), (l&r&u).sum())
    print(pd.crosstab(a.loc[l, "published_year"], a.loc[l, "deployment_stage"].replace("", "unknown")))
    print(m.groupby(["is_valid", "is_military", "needs_review"]).size())
    scope = m.is_valid & ~m.is_military & ~m.is_passenger_evtol & m.post_id.isin(a.loc[l, "post_id"])
    print(m.loc[scope].groupby(["metric_type", "normalized_unit"]).post_id.agg(["size", "nunique"]))
    print("logistics articles with eligible metrics", m.loc[scope, "post_id"].nunique())
    print("Inventory checks passed")


if __name__ == "__main__":
    main()
