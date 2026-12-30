"""Validate the full clean output. Optional comparison against a frozen clean folder."""

import argparse
from pathlib import Path
from collections import Counter
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read(path):
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def validate(out):
    a = read(out / "articles_clean.csv")
    m = read(out / "metrics_clean.csv")
    raw = read(DATA / "dronelife/dronelife_articles.csv")
    orig = read(DATA / "dronelife/dronelife_metrics.csv")
    for df, key in (
        (a, "post_id"),
        (m, "metric_id"),
        (raw, "post_id"),
        (orig, "metric_id"),
        (a, "url"),
    ):
        require(df[key].is_unique and df[key].str.strip().ne("").all(), key)
    require(set(a.post_id) == set(raw.post_id), "article coverage")
    require(set(m.post_id) <= set(a.post_id), "metric FK")
    articles = raw.set_index("post_id").loc[a.post_id].reset_index()
    for k in raw.columns:
        expected = articles[k]
        if k == "research_domains":
            expected = expected.replace("", "Chưa phân loại")
        require(
            a["source_delivery_cargo" if k == "is_delivery_cargo" else k].equals(
                expected
            ),
            k,
        )
    for col in ("published_date_utc", "modified_date_utc", "collected_at"):
        require(a[col].str.contains(r"(?:Z|[+]00:00)$").all(), col)
        pd.to_datetime(a[col], utc=True, errors="raise")
    d = pd.to_datetime(a.published_date_utc, utc=True)
    require(
        d.dt.year.eq(a.published_year.astype(int)).all()
        and d.dt.month.eq(a.published_month.astype(int)).all(),
        "UTC mismatch",
    )
    title = a.title.str.casefold().str.split().str.join(" ")
    flags = dict(
        is_duplicate_title=title.ne("") & title.duplicated(False),
        is_short=a.word_count.astype(int).lt(50),
        domain_missing=articles.research_domains.eq(""),
        is_road_traffic=a.road_evidence.ne(""),
        is_road_infrastructure=a.infrastructure_evidence.ne(""),
        is_utm_aam_candidate=a.air_evidence.ne("") & a.is_traffic_utm.eq("0"),
        logistics_candidate=a.logistics_evidence.ne("") & a.is_delivery_cargo.eq("0"),
    )
    flags["is_road_indirect"] = (
        a.indirect_evidence.ne("")
        & ~flags["is_road_traffic"]
        & ~flags["is_road_infrastructure"]
    )
    for col, expect in flags.items():
        require(a[col].eq(expect.astype(str)).all(), col)
    require(
        a.loc[a.source_delivery_cargo.eq("1"), "is_delivery_cargo"].eq("1").all(),
        "delivery preservation",
    )
    require(
        a.logistics_evidence[a.source_delivery_cargo.ne(a.is_delivery_cargo)]
        .str.startswith("title /")
        .all(),
        "delivery evidence",
    )
    ids = m.source_metric_ids.str.split(" | ", regex=False)
    require(ids.str.len().eq(m.source_count.astype(int)).all(), "source_count")
    links = m.assign(source=ids).explode("source")
    require(Counter(links.source) == Counter(orig.metric_id), "source IDs")
    source = orig.set_index("metric_id", drop=False)
    for col in ["post_id", "metric_type"]:
        require(links.source.map(source[col]).eq(links[col]).all(), col)
    for col in orig.columns:
        dest = "source_" + col if col.startswith("normalized_") else col
        require(m.metric_id.map(source[col]).eq(m[dest]).all(), dest)
    require(ids.str[0].eq(m.metric_id).all(), "representative")
    ok = m.conversion_error.eq("")
    nums = m[["value_min", "value_mid", "value_max", "normalized_value"]]
    require(
        nums[~ok].eq("").all().all() and m.normalized_unit[~ok].eq("").all(),
        "failed conversions",
    )
    x = nums[ok].astype(float)
    require(
        (
            (0 < x.value_min)
            & (x.value_min <= x.value_mid)
            & (x.value_mid <= x.value_max)
            & (x.value_mid == x.normalized_value)
        ).all(),
        "bounds",
    )
    require(
        ((x.value_min + x.value_max - 2 * x.value_mid).abs() < 1e-7).all(), "midpoint"
    )
    units = {
        "payload": ["kg"],
        "flight_range": ["km"],
        "flight_time": ["minutes"],
        "delivery_time": ["minutes"],
        "operating_cost": ["USD_per_mile", "USD_per_hour", "USD_per_delivery"],
    }
    for k, g in m[ok].groupby("metric_type"):
        require(g.normalized_unit.isin(units[k]).all(), k)
    require(
        m.delivery_basis.ne("").equals(m.metric_type.eq("delivery_time")),
        "delivery basis",
    )
    require(
        m.value_relation.eq("invalid").equals(~ok)
        and m.is_range.eq("True").equals(m.value_relation.eq("range")),
        "relation",
    )
    valid = (
        ok
        & m.value_context.eq("per_flight_spec")
        & m.is_passenger_evtol.eq("False")
        & m.bad_post_id.eq("False")
    )
    require(m.is_valid.eq(valid.astype(str)).all(), "validity")
    require(
        m.is_military.eq(
            m.scope_signal.isin(["explicit", "article_only"]).astype(str)
        ).all(),
        "military",
    )
    for frame in [a, m]:
        require(
            frame.needs_review.eq(frame.flag_reason.ne("").astype(str)).all(), "review"
        )
    require(
        m.loc[m.source_count.astype(int) > 1, "device_hint"].ne("").all(),
        "unknown device merge",
    )
    print("PASS", len(a), "articles", len(m), "metrics", len(links), "source links")
    return a, m


def compare(old, new, out):
    changes = []
    for table, key in [("articles", "post_id"), ("metrics", "metric_id")]:
        left = read(old / (table + "_clean.csv")).set_index(key)
        right = read(new / (table + "_clean.csv")).set_index(key)
        require(set(left.index) <= set(right.index), "lost ID")
        for col in left:
            for idx in left.index[left[col].ne(right.loc[left.index, col])]:
                r = right.loc[idx]
                if table == "articles":
                    reason = (
                        r.logistics_evidence
                        if col == "is_delivery_cargo"
                        else (
                            r.road_evidence
                            or r.infrastructure_evidence
                            or r.indirect_evidence
                            or r.air_evidence
                            or "Không đủ dấu hiệu trực tiếp trong tiêu đề hoặc thân bài"
                        )
                    )
                else:
                    reason = " / ".join(
                        filter(
                            None,
                            [
                                r.context_reason,
                                r.flag_reason,
                                r.scope_signal,
                                r.value_relation,
                                r.delivery_basis,
                                r.device_hint,
                                r.evidence_text[:120],
                            ],
                        )
                    )
                changes.append((table, idx, col, left.at[idx, col], r[col], reason))
        for idx in right.index.difference(left.index):
            r = right.loc[idx]
            changes.append(
                (
                    table,
                    idx,
                    "restored_source",
                    "",
                    idx,
                    "Tách vì chưa đủ khóa cùng thiết bị, điều kiện và biên. "
                    + r.evidence_text[:160],
                )
            )
        print(table, "new columns", sorted(set(right) - set(left)))
    delta = pd.DataFrame(
        changes, columns=["table", "id", "field", "before", "after", "evidence_or_rule"]
    )
    print(delta.groupby(["table", "field"]).size())
    delta.to_csv(out, index=False, encoding="utf-8-sig", lineterminator="\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input-dir", type=Path, default=DATA / "clean")
    p.add_argument("--repeat", type=Path)
    p.add_argument("--baseline", type=Path)
    p.add_argument("--diff", type=Path)
    args = p.parse_args()
    validate(args.input_dir)
    if args.repeat:
        for f in [
            "articles_clean.csv",
            "metrics_clean.csv",
            "review_generated.csv",
            "cleaning_stats.md",
        ]:
            require(
                (args.input_dir / f).read_bytes() == (args.repeat / f).read_bytes(), f
            )
        print("Repeat outputs identical")
    if args.baseline:
        if not args.diff or args.diff.exists():
            p.error("Use a new --diff file for comparison")
        compare(args.baseline, args.input_dir, args.diff)
