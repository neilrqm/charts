import asyncio
import runpy
from datetime import datetime

import pytest
from fastapi.staticfiles import StaticFiles

import data
from model import Activity, SourceInfo, StatsRequest, StatsScope, StatsType


@pytest.fixture
def load_app(monkeypatch):
    monkeypatch.delenv("CLUSTER_COLOURS", raising=False)
    monkeypatch.delenv("NBHD_COLOURS", raising=False)
    # Keep the real stats endpoint, supplying synthetic rows without Sheets or the container mount.
    rows = [
        ["Group", name, name, "2025-01-01", "2", "3", "", "", "", "", "", ""]
        for name in ("Shared name", "Harewood")
    ]
    monkeypatch.setattr(data, "get_cluster_data", lambda: rows)
    monkeypatch.setattr(data, "get_neighbourhood_data", lambda: rows)
    monkeypatch.setattr(
        data,
        "get_source_info",
        lambda scope: SourceInfo(title="Test data", url="", last_pulled=datetime(2025, 1, 1)),
    )
    monkeypatch.setattr(
        "fastapi.staticfiles.StaticFiles", lambda directory: StaticFiles(directory="app/static")
    )
    return lambda: runpy.run_module("main")["request_stats"]


def test_scope_specific_colours_and_fallback(monkeypatch, load_app):
    monkeypatch.setenv("CLUSTER_COLOURS", '{"Shared name":"#112233"}')
    monkeypatch.setenv("NBHD_COLOURS", '{"Shared name":"#445566"}')
    request_stats = load_app()
    for scope, colour in ((StatsScope.CLUSTER, "#112233"), (StatsScope.NEIGHBOURHOOD, "#445566")):
        request = StatsRequest(
            names=["Shared name", "Harewood"],
            scope=scope,
            activities={Activity.DG},
            stats_type=StatsType.NUM_ACTIVITIES,
        )
        response = asyncio.run(request_stats(request))
        chosen, fallback = [item.dataset for item in response.data]
        assert (chosen.backgroundColor, chosen.borderColor) == (colour, colour)
        assert (fallback.backgroundColor, fallback.borderColor) == data.get_colour_from_name(
            "Harewood"
        )
        assert chosen.data == [{"x": "2025-01-01", "y": 2}]


@pytest.mark.parametrize("config", ("{", "[]", '{"Name":123}', '{"Name":"#12345g"}'))
def test_invalid_configuration_reports_setting(monkeypatch, load_app, config):
    monkeypatch.setenv("CLUSTER_COLOURS", config)
    with pytest.raises(ValueError, match="CLUSTER_COLOURS"):
        load_app()
