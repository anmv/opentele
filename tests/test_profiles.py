import random
from operator import attrgetter

import pytest

from src.api import API
from src.devices import AndroidDevice, LinuxDevice, SystemInfo, WindowsDevice, iOSDeivce, macOSDevice


DESKTOP_RELEASES = {
    227: ["6.9.3"],
    229: [
        "7.1.1", "7.1.2", "7.1.3", "7.1.4", "7.1.5",
        "7.2.5", "7.2.7", "7.2.8", "7.2.9",
    ],
    233: ["7.4.0", "7.4.1", "7.4.2", "7.4.3", "7.4.4"],
}

profile_values = attrgetter(
    "api_id", "api_hash", "device_model", "system_version", "app_version",
    "lang_code", "system_lang_code", "lang_pack",
)


@pytest.mark.parametrize("profile_type", [
    API.TelegramDesktop, API.TelegramAndroid, API.TelegramAndroidX, API.TelegramIOS,
    API.TelegramMacOS, API.TelegramWeb_Z, API.TelegramWeb_K, API.Webogram,
])
def test_profile_constructor_keeps_class_defaults(profile_type):
    assert profile_values(profile_type()) == profile_values(profile_type)


def test_desktop_default_version_and_override():
    assert API.TelegramDesktop().app_version == "6.9.3 x64"
    assert API.TelegramDesktop(app_version="custom version").app_version == "custom version"
    assert API.TelegramDesktop.Generate().app_version == "6.9.3 x64"


@pytest.mark.parametrize("system,device_type", [
    ("windows", WindowsDevice), ("macos", macOSDevice), ("linux", LinuxDevice),
])
def test_desktop_legacy_calls_keep_device_selection(system, device_type):
    unique_id = "legacy-profile"
    device = device_type.RandomDevice(unique_id)
    legacy = API.TelegramDesktop.Generate(system, unique_id)
    explicit = API.TelegramDesktop.Generate(system, unique_id, layer=227)

    assert (legacy.device_model, legacy.system_version) == (device.model, device.version)
    assert legacy.app_version == "6.9.3 x64"
    assert legacy.lang_pack == "tdesktop"
    assert profile_values(explicit) == profile_values(legacy)


@pytest.mark.parametrize("layer,releases", DESKTOP_RELEASES.items())
def test_desktop_random_choice_uses_every_stable_release(monkeypatch, layer, releases):
    choices = iter(releases)

    def choose(versions):
        assert versions == releases
        return next(choices)

    monkeypatch.setattr(random, "choice", choose)
    for version in releases:
        assert API.TelegramDesktop.Generate("windows", layer=layer).app_version == f"{version} x64"


@pytest.mark.parametrize("layer", [229, 233])
@pytest.mark.parametrize("system,suffix,os_prefix", [
    ("windows", " x64", "Windows 11 x64"),
    ("macos", " arm64", "macOS "),
    ("linux", "", "Linux "),
])
def test_desktop_versions_and_platforms_are_repeatable(
        monkeypatch, layer, system, suffix, os_prefix):
    def unexpected_choice(_versions):
        pytest.fail("The app version should depend on the supplied unique ID.")

    monkeypatch.setattr(random, "choice", unexpected_choice)
    unique_id = "layer-profile"
    profile = API.TelegramDesktop.Generate(system, unique_id, layer=layer)
    repeated = API.TelegramDesktop.Generate(system, unique_id, layer=layer)

    assert profile.app_version in {version + suffix for version in DESKTOP_RELEASES[layer]}
    assert profile.system_version.startswith(os_prefix)
    assert profile.lang_pack == "tdesktop"
    assert profile_values(repeated) == profile_values(profile)


@pytest.mark.parametrize("system,expected_pairs", [
    ("windows", {
        ("Surface Laptop 5", "Windows 11 x64"),
        ("Latitude 5440", "Windows 11 x64"),
        ("ThinkPad T14 Gen 3", "Windows 11 x64"),
    }),
    ("macos", {
        ("MacBook Air", "macOS 15.8.3"),
        ("MacBook Pro", "macOS 26.7.3"),
        ("Mac mini", "macOS 27.2.1"),
    }),
])
def test_desktop_uses_only_supported_device_pairs(system, expected_pairs):
    profiles = [API.TelegramDesktop.Generate(system, str(index), layer=229) for index in range(24)]
    assert {(profile.device_model, profile.system_version) for profile in profiles} == expected_pairs


def test_desktop_rejects_an_unsupported_layer():
    with pytest.raises(ValueError, match=r"234.*227, 229, 233"):
        API.TelegramDesktop.Generate("windows", layer=234)


@pytest.mark.parametrize("index,model,system_version", [
    (0, "iPhone 15", "26.7.3"),
    (1, "iPhone 16 Pro", "26.7.3"),
    (2, "iPhone 17", "27.2.1"),
    (3, "iPhone Air", "27.2.1"),
    (4, "iPhone 18 Pro", "27.2.1"),
    (5, "iPhone 18 Pro Max", "27.2.1"),
    (6, "iPhone Duo", "27.2.1"),
])
def test_ios_layer_233_uses_valid_pairs(monkeypatch, index, model, system_version):
    monkeypatch.setattr(SystemInfo, "_strtohashid", classmethod(lambda cls, unique_id: index))

    profile = API.TelegramIOS.Generate("ios-profile", layer=233)
    assert (profile.device_model, profile.system_version) == (model, system_version)
    assert profile.app_version == "13.2 (36535) "
    assert profile.lang_pack == "ios"


@pytest.mark.parametrize("profile_type,device_type", [
    (API.TelegramIOS, iOSDeivce), (API.TelegramAndroid, AndroidDevice),
    (API.TelegramAndroidX, AndroidDevice), (API.TelegramMacOS, macOSDevice),
])
def test_legacy_mobile_and_native_mac_keep_their_defaults(profile_type, device_type):
    unique_id = "legacy-profile"
    device = device_type.RandomDevice(unique_id)
    profile = profile_type.Generate(unique_id)
    assert (profile.device_model, profile.system_version) == (device.model, device.version)
    assert profile.app_version == profile_type.app_version
    assert profile.lang_pack == profile_type.lang_pack


def test_ios_rejects_layer_229():
    with pytest.raises(ValueError, match=r"229.*233"):
        API.TelegramIOS.Generate(layer=229)


@pytest.mark.parametrize("profile_type", [API.TelegramAndroid, API.TelegramAndroidX, API.TelegramMacOS])
def test_other_families_reject_an_explicit_layer(profile_type):
    with pytest.raises(ValueError, match=r"does not support selecting a layer"):
        profile_type.Generate(layer=233)
