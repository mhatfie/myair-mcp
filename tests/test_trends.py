"""Tests for the therapy trends summary."""

import datetime as dt

from trends import compare_windows

END = dt.date(2026, 11, 30)


def _night(days_before_end: int, usage=400, ahi=2.0, leak=10.0, score=90) -> dict:
    return {
        "date": (END - dt.timedelta(days=days_before_end)).isoformat(),
        "usage_minutes": usage,
        "ahi": ahi,
        "leak_95th_l_per_min": leak,
        "myair_score": score,
    }


def _unused_night(days_before_end: int) -> dict:
    return _night(days_before_end, usage=0, ahi=0, leak=0, score=0)


def test_compares_recent_nights_with_the_nights_before():
    records = [
        _night(0, usage=420, ahi=1.0, leak=8.0, score=95),
        _night(1, usage=400, ahi=2.0, leak=9.0, score=90),
        _night(2, usage=300, ahi=4.0, leak=20.0, score=70),
        _night(3, usage=360, ahi=3.0, leak=16.0, score=80),
        _night(4, usage=10, ahi=99.0, leak=99.0, score=1),
    ]
    assert compare_windows(records, END, 2) == {
        "recent": {
            "start": "2026-11-29",
            "end": "2026-11-30",
            "nights_recorded": 2,
            "nights_used": 2,
            "ahi": {"average": 1.5, "nights": 2},
            "leak_95th_l_per_min": {"average": 8.5, "nights": 2},
            "usage_minutes": {"average": 410.0, "nights": 2},
            "myair_score": {"average": 92.5, "nights": 2},
        },
        "previous": {
            "start": "2026-11-27",
            "end": "2026-11-28",
            "nights_recorded": 2,
            "nights_used": 2,
            "ahi": {"average": 3.5, "nights": 2},
            "leak_95th_l_per_min": {"average": 18.0, "nights": 2},
            "usage_minutes": {"average": 330.0, "nights": 2},
            "myair_score": {"average": 75.0, "nights": 2},
        },
        "change": {
            "ahi": -2.0,
            "leak_95th_l_per_min": -9.5,
            "usage_minutes": 80.0,
            "myair_score": 17.5,
        },
    }


def test_unused_nights_lower_usage_and_score_but_not_ahi_or_leak():
    recent = compare_windows([_night(0), _unused_night(1)], END, 2)["recent"]
    assert (recent["nights_recorded"], recent["nights_used"]) == (2, 1)
    assert recent["ahi"] == {"average": 2.0, "nights": 1}
    assert recent["leak_95th_l_per_min"] == {"average": 10.0, "nights": 1}
    assert recent["usage_minutes"] == {"average": 200.0, "nights": 2}
    assert recent["myair_score"] == {"average": 45.0, "nights": 2}


def test_window_of_only_unused_nights_has_no_ahi_or_leak():
    result = compare_windows([_unused_night(0), _night(1)], END, 1)
    assert result["recent"]["ahi"] == {"average": None, "nights": 0}
    assert result["recent"]["leak_95th_l_per_min"] == {"average": None, "nights": 0}
    assert result["change"]["ahi"] is None
    assert result["change"]["usage_minutes"] == -400.0


def test_missing_value_is_skipped_only_for_its_own_metric():
    recent = compare_windows([_night(0), _night(1, leak=None)], END, 2)["recent"]
    assert recent["leak_95th_l_per_min"] == {"average": 10.0, "nights": 1}
    assert recent["ahi"] == {"average": 2.0, "nights": 2}


def test_measured_zero_ahi_on_a_used_night_counts():
    recent = compare_windows([_night(0, ahi=0), _night(1, ahi=3.0)], END, 2)["recent"]
    assert recent["ahi"] == {"average": 1.5, "nights": 2}


def test_night_with_missing_usage_is_not_counted_as_used():
    recent = compare_windows([_night(0), _night(1, usage=None, ahi=8.0)], END, 2)["recent"]
    assert (recent["nights_recorded"], recent["nights_used"]) == (2, 1)
    assert recent["ahi"] == {"average": 2.0, "nights": 1}
    assert recent["usage_minutes"] == {"average": 400.0, "nights": 1}


def test_short_history_leaves_previous_window_and_change_empty():
    result = compare_windows([_night(0), _night(1)], END, 7)
    assert result["recent"]["nights_recorded"] == 2
    assert result["previous"]["nights_recorded"] == 0
    assert result["previous"]["ahi"] == {"average": None, "nights": 0}
    assert set(result["change"].values()) == {None}


def test_night_without_a_record_does_not_pull_in_an_older_night():
    result = compare_windows([_night(0), _night(2, ahi=6.0)], END, 2)
    assert result["recent"]["ahi"] == {"average": 2.0, "nights": 1}
    assert result["previous"]["ahi"] == {"average": 6.0, "nights": 1}
