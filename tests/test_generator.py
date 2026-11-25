import json, glob, os
import pytest
from flatpack_wheelchair import api, params, design, checks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_defaults_are_analysed_and_clean():
    r = api.validate({})
    assert r["ok"] and r["status"] == "analysed configuration"
    assert r["info"]["clashes"] == {}
    assert 18.5 < r["info"]["frame_mass_kg"] < 19.6


def test_offroad_default():
    r = api.validate({"caster_kit": "offroad", "caster_size": 8})
    assert r["ok"] and r["status"] == "analysed configuration"


@pytest.mark.parametrize("path", sorted(glob.glob(os.path.join(ROOT, "presets", "*.json"))))
def test_presets_validate(path):
    r = api.validate(json.load(open(path))["params"])
    assert r["ok"], r["errors"]


@pytest.mark.parametrize("bad, rule", [
    ({"caster_kit": "everyday", "caster_size": 8}, "caster_kit_size"),
    ({"caster_kit": "offroad", "caster_size": 4}, "caster_kit_size"),
    ({"seat_height_front": 440, "seat_height_rear": 470}, "seat_rake"),
    ({"caster_size": 4, "caster_arm_shift": -30}, "arm_in_slots"),
    ({"caster_kit": "offroad", "caster_size": 6, "caster_arm_shift": -30}, "offroad_height"),
])
def test_rules_reject(bad, rule):
    r = api.validate(bad)
    assert not r["ok"]
    assert any(e.get("rule") == rule for e in r["errors"]), r["errors"]


def test_out_of_hard_range():
    r = api.validate({"seat_width": 600})
    assert not r["ok"]


@pytest.mark.parametrize("k", ["seat_width", "seat_depth", "back_height"])
def test_range_ends_build(k):
    s = params.SCHEMA[k]
    for v in (s["min"], s["max"]):
        r = api.validate({k: v})
        assert r["ok"], (k, v, r["errors"])


def test_clash_detector_finds_a_clash():
    A = design.build_D({"fx_y": -40.0})
    assert checks.interference(A)


def test_schema_file_in_sync():
    on_disk = json.load(open(os.path.join(ROOT, "parameters.schema.json")))
    assert on_disk == json.loads(json.dumps(params.schema_json(), ensure_ascii=False))


def test_generate_writes_files(tmp_path):
    r = api.generate({}, str(tmp_path), nest=False)
    assert r["ok"]
    assert (tmp_path / "report.json").exists() and (tmp_path / "bom.csv").exists() and (tmp_path / "model.json").exists()
    assert len(list((tmp_path / "dxf").glob("*.dxf"))) >= 15
