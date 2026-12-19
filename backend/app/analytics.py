from collections import defaultdict
from datetime import datetime, timedelta
from statistics import mean, stdev
from math import sqrt
from .db import db


def post_metrics(post):
    engagements = post["likes"] + post["comments"] + post["shares"] + post["saves"]
    impressions = post["impressions"]
    return {
        "engagements": engagements,
        "engagement_rate": round(engagements / impressions * 100, 2) if impressions else 0,
        "share_rate": round(post["shares"] / impressions * 100, 2) if impressions else 0,
        "save_rate": round(post["saves"] / impressions * 100, 2) if impressions else 0,
    }


def _confidence(n):
    if n >= 12:
        return "strong"
    if n >= 5:
        return "moderate"
    return "early"


def _drift(posts):
    """Compare the latest 30-day slice with the preceding 30 days in the dataset."""
    dated = []
    for post in posts:
        try:
            dated.append((datetime.fromisoformat(post["posted_at"].replace("Z", "+00:00")).date(), post))
        except (ValueError, TypeError):
            continue
    if not dated:
        return {"available": False, "message": "Not enough dated posts to compare audience preference windows.", "items": []}
    latest = max(d for d, _ in dated)
    current_start = latest - timedelta(days=29)
    previous_start = current_start - timedelta(days=30)
    current = [p for d, p in dated if current_start <= d <= latest]
    previous = [p for d, p in dated if previous_start <= d < current_start]
    if len(current) < 3 or len(previous) < 3:
        return {"available": False, "message": "Add at least three posts in each comparison window to detect meaningful drift.", "items": [], "current_posts": len(current), "previous_posts": len(previous)}

    def distribution(rows, key):
        counts = defaultdict(int)
        for row in rows:
            counts[row[key]] += 1
        total = max(len(rows), 1)
        return {name: count / total for name, count in counts.items()}

    changes = []
    for label, key in [("topic", "topic"), ("format", "format")]:
        now, before = distribution(current, key), distribution(previous, key)
        for name in set(now) | set(before):
            delta = now.get(name, 0) - before.get(name, 0)
            if abs(delta) >= .12:
                changes.append({"dimension": label, "name": name, "change_points": round(delta * 100), "direction": "rising" if delta > 0 else "cooling"})
    changes.sort(key=lambda x: abs(x["change_points"]), reverse=True)
    return {
        "available": True,
        "current_window": f"{current_start.isoformat()} – {latest.isoformat()}",
        "previous_window": f"{previous_start.isoformat()} – {(current_start - timedelta(days=1)).isoformat()}",
        "current_posts": len(current),
        "previous_posts": len(previous),
        "items": changes[:6],
        "message": "Preference mix is shifting; treat this as a descriptive signal, not proof of changing individual preferences." if changes else "No large topic or format mix shift detected between these windows.",
    }


def _forecasts(format_rows):
    output = []
    for row in format_rows:
        n = row["posts"]
        rates = row.get("sample_rates", [])
        if n < 2 or len(rates) < 2:
            low = high = row["rate"]
        else:
            se = stdev(rates) / sqrt(n)
            low = max(0, row["rate"] - 1.96 * se)
            high = row["rate"] + 1.96 * se
        output.append({
            "format": row["name"],
            "expected_rate": round(row["rate"], 2),
            "low": round(low, 2),
            "high": round(high, 2),
            "posts": n,
            "confidence": _confidence(n),
            "note": "Historical average with an approximate 95% uncertainty range; not a guaranteed forecast." if n >= 2 else "Insufficient sample for a useful range; collect more comparable posts.",
        })
    return output


def dashboard_data(brand_id):
    with db() as conn:
        brand = conn.execute("SELECT * FROM brands WHERE id=?", (brand_id,)).fetchone()
        if not brand:
            return None
        posts = [dict(row) for row in conn.execute("SELECT * FROM posts WHERE brand_id=? ORDER BY posted_at", (brand_id,)).fetchall()]
        comments = [dict(row) for row in conn.execute("SELECT * FROM audience_comments WHERE brand_id=?", (brand_id,)).fetchall()]
        competitors = [dict(row) for row in conn.execute("SELECT * FROM competitor_posts WHERE brand_id=? ORDER BY posted_at DESC", (brand_id,)).fetchall()] if conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='competitor_posts'").fetchone() else []

    for post in posts:
        post.update(post_metrics(post))
    total_impressions = sum(post["impressions"] for post in posts)
    total_engagements = sum(post["engagements"] for post in posts)
    avg_er = round(mean([post["engagement_rate"] for post in posts]), 2) if posts else 0
    by_format, by_topic, by_hour, by_day = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    for post in posts:
        by_format[post["format"]].append(post["engagement_rate"])
        by_topic[post["topic"]].append(post["engagement_rate"])
        try:
            by_hour[int(post["posted_at"][11:13])].append(post["engagement_rate"])
            by_day[post["posted_at"][:10]].append(post["engagement_rate"])
        except (ValueError, IndexError, TypeError):
            continue

    format_rows = [{"name": name, "rate": round(mean(values), 2), "posts": len(values), "sample_rates": values} for name, values in by_format.items()]
    topic_rows = [{"name": name, "rate": round(mean(values), 2), "posts": len(values)} for name, values in by_topic.items()]
    format_rows.sort(key=lambda row: row["rate"], reverse=True)
    topic_rows.sort(key=lambda row: row["rate"], reverse=True)
    hour_rows = [{"hour": f"{hour:02d}:00", "rate": round(mean(values), 2), "posts": len(values)} for hour, values in sorted(by_hour.items())]
    daily = [{"date": day, "rate": round(mean(values), 2)} for day, values in sorted(by_day.items())]

    sentiment = defaultdict(int)
    topic_sentiment = defaultdict(lambda: defaultdict(int))
    for comment in comments:
        sentiment[comment["sentiment"]] += 1
        topic_sentiment[comment["topic"]][comment["sentiment"]] += 1
    sentiment_topics = [{"topic": topic, **dict(values)} for topic, values in topic_sentiment.items()]
    sentiment_topics.sort(key=lambda row: sum(v for k, v in row.items() if k != "topic"), reverse=True)

    competitor_groups = defaultdict(list)
    for row in competitors:
        impressions = max(1, row["impressions"])
        competitor_groups[row["competitor"]].append(row["engagements"] / impressions * 100)
    competitor_benchmarks = [{"name": name, "rate": round(mean(rates), 2), "posts": len(rates)} for name, rates in competitor_groups.items()]
    competitor_benchmarks.sort(key=lambda row: row["rate"], reverse=True)

    best = sorted(posts, key=lambda row: row["engagement_rate"], reverse=True)[:5]
    worst = sorted(posts, key=lambda row: row["engagement_rate"])[:4]
    clean_formats = [{k: v for k, v in row.items() if k != "sample_rates"} for row in format_rows]
    return {
        "brand": dict(brand),
        "summary": {
            "posts": len(posts), "impressions": total_impressions, "engagements": total_engagements,
            "avg_engagement_rate": avg_er,
            "comments_analysed": len(comments),
            "positive_share": round(sentiment["positive"] / len(comments) * 100) if comments else 0,
        },
        "formats": clean_formats,
        "topics": topic_rows,
        "hours": hour_rows,
        "daily": daily[-30:],
        "sentiment": dict(sentiment),
        "sentiment_topics": sentiment_topics,
        "best_posts": best,
        "underperformers": worst,
        "drift": _drift(posts),
        "forecasts": _forecasts(format_rows),
        "competitors": competitor_benchmarks,
        "competitive_sample": len(competitors),
        "data_sources": {
            "synthetic": sum(post["source"] == "synthetic" for post in posts),
            "imported": sum(post["source"] != "synthetic" for post in posts),
        },
    }


def build_insights(data):
    formats, topics, hours = data["formats"], data["topics"], data["hours"]
    insights = []
    if formats:
        top = formats[0]
        insights.append({"title": f"{top['name']} is currently leading", "body": f"{top['name']} averages {top['rate']:.2f}% engagement across {top['posts']} posts.", "kind": "format", "confidence": _confidence(top["posts"])})
    if topics:
        top = topics[0]
        insights.append({"title": f"Audience responds to {top['name'].lower()}", "body": f"This topic averages {top['rate']:.2f}% engagement across {top['posts']} posts.", "kind": "topic", "confidence": _confidence(top["posts"])})
    if hours:
        top = max(hours, key=lambda row: row["rate"])
        insights.append({"title": f"Promising publishing window: {top['hour']}", "body": f"Posts at this hour average {top['rate']:.2f}% engagement across {top['posts']} posts. Treat this as a correlation, not proof of causation.", "kind": "timing", "confidence": _confidence(top["posts"])})
    return insights
