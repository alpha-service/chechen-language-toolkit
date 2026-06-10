from nohcho.languages import CHECHEN, resolve


def test_resolve_canonical():
    assert resolve("che") is CHECHEN


def test_resolve_aliases():
    assert resolve("ce").code == "che"
    assert resolve("Russian").code == "rus"
    assert resolve("EN").code == "eng"


def test_resolve_unknown_fails_fast():
    import pytest

    with pytest.raises(ValueError):
        resolve("xx")


def test_chechen_has_no_nllb_code():
    # Guards the assumption that NLLB-200 base lacks Chechen.
    assert CHECHEN.nllb is None
    assert CHECHEN.mms_tts == "che"
