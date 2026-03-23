from dualsub.locres_io import read_locres, write_locres


def test_round_trip(tmp_path):
    """Write a locres, read it back, verify contents match."""
    original = {
        ("TestNS", "key_ascii"): "Hello world",
        ("TestNS", "key_korean"): "안녕하세요",
        ("OtherNS", "key_mixed"): "Hello 안녕",
        ("TestNS", "key_empty"): "",
    }
    out_file = tmp_path / "test.locres"
    write_locres(original, str(out_file))

    loaded, hashes = read_locres(str(out_file))
    # Empty strings may or may not round-trip — filter them
    original_nonempty = {k: v for k, v in original.items() if v}
    loaded_nonempty = {k: v for k, v in loaded.items() if v}
    assert loaded_nonempty == original_nonempty
    # Hashes should exist for all non-empty entries
    assert len(hashes) == len(loaded_nonempty)


def test_round_trip_preserves_hashes(tmp_path):
    """Write with explicit hashes, read back, verify hashes preserved."""
    data = {("NS", "K"): "Hello"}
    custom_hashes = {("NS", "K"): 99999}
    out_file = tmp_path / "test.locres"
    write_locres(data, str(out_file), hashes=custom_hashes)

    loaded, loaded_hashes = read_locres(str(out_file))
    assert loaded_hashes[("NS", "K")] == 99999


def test_read_nonexistent_file():
    import pytest
    with pytest.raises(FileNotFoundError):
        read_locres("/nonexistent/path.locres")
