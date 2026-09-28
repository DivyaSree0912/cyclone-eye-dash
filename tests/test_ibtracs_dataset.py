"""Unit and integration tests for generalized IBTrACS loading and wind provenance policy."""

from __future__ import annotations

import io
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ml.data.ibtracs_dataset import (
    IBTrACSReader,
    StormMetadata,
    WindSource,
    WindSourcePolicy,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_IBTRACS_PATH = PROJECT_ROOT / "data" / "raw" / "ibtracs" / "ibtracs.NI.list.v04r01.csv"


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def synthetic_ibtracs_csv(tmp_path: Path) -> Path:
    """Create a temporary synthetic IBTrACS CSV file with units row and multiple storms."""
    csv_text = (
        "SID,SEASON,NUMBER,BASIN,SUBBASIN,NAME,ISO_TIME,NATURE,LAT,LON,WMO_WIND,WMO_PRES,USA_WIND,USA_PRES\n"
        " ,Year, , , , , , ,degrees_north,degrees_east,kts,mb,kts,mb\n"
        # Storm 1: Both WMO and USA available
        "2020001N10080,2020,1,NI,BB,ALPHA,2020-05-01 00:00:00,TS,10.0,85.0,40,996,45,994\n"
        # Storm 1: WMO missing, USA present (fallback case)
        "2020001N10080,2020,1,NI,BB,ALPHA,2020-05-01 06:00:00,TS,11.0,85.5, , ,50,990\n"
        # Storm 1: Both missing
        "2020001N10080,2020,1,NI,BB,ALPHA,2020-05-01 12:00:00,TS,12.0,86.0, , , , \n"
        # Storm 2: Unnamed, USA only
        "2021002N12070,2021,2,NI,AS,NOT_NAMED,2021-06-01 00:00:00,NR,12.0,70.0, , ,30,1000\n"
        "2021002N12070,2021,2,NI,AS,NOT_NAMED,2021-06-01 06:00:00,NR,12.5,70.5, , ,35,998\n"
        # Storm 3: WMO only
        "2022003N15090,2022,3,NI,BB,BETA,2022-10-10 00:00:00,TS,15.0,90.0,55,985, , \n"
    )
    p = tmp_path / "mock_ibtracs.csv"
    p.write_text(csv_text, encoding="utf-8")
    return p


# ─────────────────────────────────────────────────────────────────────────────
# Storm Metadata Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_storm_metadata_properties():
    meta = StormMetadata(
        storm_id="2020136N10088",
        storm_name="AMPHAN",
        basin="NI",
        subbasin="BB",
        season=2020,
        start_time=datetime(2020, 5, 15, 6, 0, tzinfo=timezone.utc),
        end_time=datetime(2020, 5, 21, 12, 0, tzinfo=timezone.utc),
        num_observations=51,
        num_wind_observations=50,
        max_wind_kts=145.0,
        min_pressure_hpa=901.0,
        has_wmo_wind=True,
        has_usa_wind=True,
    )
    assert meta.storm_id == "2020136N10088"
    assert meta.storm_name == "AMPHAN"
    assert meta.is_named is True
    assert meta.duration_hours == 150.0

    d = meta.to_dict()
    assert d["storm_id"] == "2020136N10088"
    assert d["season"] == 2020
    assert d["is_named"] is True
    assert "start_time" in d


def test_unnamed_storm_metadata():
    meta = StormMetadata(
        storm_id="2021002N12070",
        storm_name=None,
        basin="NI",
        subbasin="AS",
        season=2021,
        start_time=datetime(2021, 6, 1, 0, 0, tzinfo=timezone.utc),
        end_time=datetime(2021, 6, 1, 6, 0, tzinfo=timezone.utc),
        num_observations=2,
        num_wind_observations=2,
        max_wind_kts=35.0,
        min_pressure_hpa=998.0,
        has_wmo_wind=False,
        has_usa_wind=True,
    )
    assert meta.storm_name is None
    assert meta.is_named is False


# ─────────────────────────────────────────────────────────────────────────────
# Wind Policy Fallback Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_wind_source_policy_wmo_first(synthetic_ibtracs_csv: Path):
    reader = IBTrACSReader(synthetic_ibtracs_csv)
    obs = reader.get_storm_observations("2020001N10088" if False else "2020001N10080", wind_policy=WindSourcePolicy.WMO_FIRST)

    assert len(obs) == 3

    # Row 0: Both WMO (40) and USA (45) present -> WMO preferred
    assert obs.iloc[0]["wind_kts"] == 40.0
    assert obs.iloc[0]["wind_source"] == WindSource.WMO.value

    # Row 1: WMO missing, USA present (50) -> USA fallback
    assert obs.iloc[1]["wind_kts"] == 50.0
    assert obs.iloc[1]["wind_source"] == WindSource.USA.value

    # Row 2: Both missing -> NaN with None source
    assert np.isnan(obs.iloc[2]["wind_kts"])
    assert pd.isna(obs.iloc[2]["wind_source"]) or obs.iloc[2]["wind_source"] is None


def test_wind_source_policy_usa_first(synthetic_ibtracs_csv: Path):
    reader = IBTrACSReader(synthetic_ibtracs_csv)
    obs = reader.get_storm_observations("2020001N10080", wind_policy=WindSourcePolicy.USA_FIRST)

    # Row 0: Both present -> USA (45) preferred
    assert obs.iloc[0]["wind_kts"] == 45.0
    assert obs.iloc[0]["wind_source"] == WindSource.USA.value


def test_wind_source_policy_wmo_only(synthetic_ibtracs_csv: Path):
    reader = IBTrACSReader(synthetic_ibtracs_csv)
    obs = reader.get_storm_observations("2020001N10080", wind_policy=WindSourcePolicy.WMO_ONLY)

    # Row 1 has USA (50) but no WMO -> must be NaN because policy is WMO_ONLY
    assert np.isnan(obs.iloc[1]["wind_kts"])
    assert pd.isna(obs.iloc[1]["wind_source"]) or obs.iloc[1]["wind_source"] is None


def test_wind_source_policy_usa_only(synthetic_ibtracs_csv: Path):
    reader = IBTrACSReader(synthetic_ibtracs_csv)
    obs = reader.get_storm_observations("2022003N15090", wind_policy=WindSourcePolicy.USA_ONLY)

    # Storm 3 has WMO (55) but no USA -> must be NaN because policy is USA_ONLY
    assert np.isnan(obs.iloc[0]["wind_kts"])
    assert pd.isna(obs.iloc[0]["wind_source"]) or obs.iloc[0]["wind_source"] is None


def test_require_valid_wind_filter(synthetic_ibtracs_csv: Path):
    reader = IBTrACSReader(synthetic_ibtracs_csv)
    obs_all = reader.get_storm_observations("2020001N10080", require_valid_wind=False)
    obs_valid = reader.get_storm_observations("2020001N10080", require_valid_wind=True)

    assert len(obs_all) == 3
    assert len(obs_valid) == 2
    assert all(obs_valid["wind_kts"] > 0)


# ─────────────────────────────────────────────────────────────────────────────
# Real IBTrACS Archive Integration Tests
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not REAL_IBTRACS_PATH.exists(), reason="Real IBTrACS archive file not present")
def test_real_ibtracs_total_storms():
    reader = IBTrACSReader(REAL_IBTRACS_PATH)
    all_sids = reader.list_storm_ids()
    assert len(all_sids) == 1858


@pytest.mark.skipif(not REAL_IBTRACS_PATH.exists(), reason="Real IBTrACS archive file not present")
def test_real_ibtracs_modern_era_storms():
    reader = IBTrACSReader(REAL_IBTRACS_PATH)
    modern_sids = reader.list_storm_ids(season_min=2014)
    assert len(modern_sids) == 141


@pytest.mark.skipif(not REAL_IBTRACS_PATH.exists(), reason="Real IBTrACS archive file not present")
def test_real_amphan_metadata():
    reader = IBTrACSReader(REAL_IBTRACS_PATH)
    meta = reader.get_storm_metadata("2020136N10088")
    assert meta is not None
    assert meta.storm_id == "2020136N10088"
    assert meta.storm_name == "AMPHAN"
    assert meta.season == 2020
    assert meta.basin == "NI"
    assert meta.subbasin == "BB"
    assert meta.num_observations == 51
    assert meta.num_wind_observations == 50
    assert meta.max_wind_kts == 145.0
    assert meta.min_pressure_hpa == 901.0
    assert meta.has_wmo_wind is True
    assert meta.has_usa_wind is True


@pytest.mark.skipif(not REAL_IBTRACS_PATH.exists(), reason="Real IBTrACS archive file not present")
def test_real_amphan_wind_provenance():
    reader = IBTrACSReader(REAL_IBTRACS_PATH)
    obs = reader.get_storm_observations("2020136N10088", wind_policy=WindSourcePolicy.WMO_FIRST, require_valid_wind=True)
    assert len(obs) == 50
    counts = obs["wind_source"].value_counts().to_dict()
    assert counts.get("WMO") == 44
    assert counts.get("USA") == 6


@pytest.mark.skipif(not REAL_IBTRACS_PATH.exists(), reason="Real IBTrACS archive file not present")
def test_nonexistent_storm_sid():
    reader = IBTrACSReader(REAL_IBTRACS_PATH)
    assert reader.get_storm_metadata("NONEXISTENT_9999") is None
    obs = reader.get_storm_observations("NONEXISTENT_9999")
    assert obs.empty
