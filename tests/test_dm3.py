import pytest
from custom_components.tcp_mixer.dm3 import db_to_yamaha, yamaha_to_db
from custom_components.tcp_mixer.coordinator import configured_channels


@pytest.mark.parametrize(("db", "raw"), [(0, 0), (10, 1000), (-12.3, -1230), (None, -32768)])
def test_db_conversion(db, raw):
    assert db_to_yamaha(db) == raw


def test_reverse_conversion():
    assert yamaha_to_db(-32768) is None
    assert yamaha_to_db(-1230) == -12.3


def test_bounds():
    with pytest.raises(ValueError):
        db_to_yamaha(10.1)


def test_all_channel_inventory():
    channels = configured_channels({})
    assert len(channels) == 26
    assert channels[0].key == "input_mono_1"
    assert channels[-1].key == "output_matrix_2"


def test_selection_filtering():
    channels = configured_channels({"input_mono": ["1", "3"], "output_mix": ["2"], "output_matrix": []})
    keys = {c.key for c in channels}
    assert {"input_mono_1", "input_mono_3", "output_mix_2"} <= keys
    assert "input_mono_2" not in keys
    assert "output_matrix_1" not in keys
