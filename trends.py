"""Compare average CPAP therapy numbers across two adjacent windows of nights.

Works on the normalized records from `MyAirClient.get_sleep_records`.
"""

import datetime as dt

# An unused night has no breathing or leak data, so its zeros are not measurements.
USED_NIGHT_METRICS = ("ahi", "leak_95th_l_per_min")
# An unused night is a real 0 here: it is no usage, and usage is most of the myAir score.
ALL_NIGHT_METRICS = ("usage_minutes", "myair_score")


def _average(records: list[dict], metric: str) -> dict:
    values = [r[metric] for r in records if r[metric] is not None]
    average = round(sum(values) / len(values), 2) if values else None
    return {"average": average, "nights": len(values)}


def _summarize_window(records: list[dict], end: dt.date, days: int) -> dict:
    start = end - dt.timedelta(days=days - 1)
    recorded = [r for r in records if start.isoformat() <= r["date"] <= end.isoformat()]
    used = [r for r in recorded if r["usage_minutes"]]
    return {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "nights_recorded": len(recorded),
        "nights_used": len(used),
        **{metric: _average(used, metric) for metric in USED_NIGHT_METRICS},
        **{metric: _average(recorded, metric) for metric in ALL_NIGHT_METRICS},
    }


def _change(recent: dict, previous: dict) -> float | None:
    if recent["average"] is None or previous["average"] is None:
        return None
    return round(recent["average"] - previous["average"], 2)


def compare_windows(records: list[dict], end: dt.date, days: int) -> dict:
    """Summarize the `days` nights ending on `end` and the `days` nights before them.

    Windows are calendar ranges, so a night with no record shortens
    `nights_recorded` instead of pulling in an older night.
    """
    recent = _summarize_window(records, end, days)
    previous = _summarize_window(records, end - dt.timedelta(days=days), days)
    metrics = USED_NIGHT_METRICS + ALL_NIGHT_METRICS
    return {
        "recent": recent,
        "previous": previous,
        "change": {metric: _change(recent[metric], previous[metric]) for metric in metrics},
    }
