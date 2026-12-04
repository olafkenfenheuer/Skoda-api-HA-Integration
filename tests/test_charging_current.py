"""Tests for the charging current (setChargingCurrent, API 1.3.0)."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.skoda_api_connect.api import SkodaApi, SkodaVehicle
from custom_components.skoda_api_connect.const import CONF_API_KEY, CONF_READ_ONLY, CONF_VINS, DOMAIN

from .conftest import VIN, make_vehicle

GET = "custom_components.skoda_api_connect.api.SkodaApi.get_vehicle"
API = "custom_components.skoda_api_connect.api.SkodaApi"


def _vehicle(parameters: list | None, **settings) -> SkodaVehicle:
    """Build a vehicle that lists setChargingCurrent with the given vehicle dependent parameters."""
    vehicle = make_vehicle()
    vehicle.data["operations"] = [
        {"name": "setChargingCurrent", "vehicleDependentParameters": parameters or []},
    ]
    vehicle.data["charging"]["settings"].update(settings)
    return vehicle


def _entity(hass: HomeAssistant, domain: str, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id(domain, "skoda_api_connect", f"{VIN}_{key}")


async def _setup(hass: HomeAssistant, entry: MockConfigEntry, vehicle: SkodaVehicle):
    entry.add_to_hass(hass)
    with patch(GET, new=AsyncMock(return_value=vehicle)):
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry.runtime_data


@pytest.mark.parametrize(
    ("parameters", "expected"),
    [
        (["chargingCurrent"], "chargingCurrent"),
        (["maxChargingCurrentAmpere"], "maxChargingCurrentAmpere"),
        ([{"name": "maxChargingCurrentAmpere"}], "maxChargingCurrentAmpere"),
        ([], None),
        (["somethingElse"], None),
    ],
)
def test_vehicle_names_the_field_it_accepts(parameters: list, expected: str | None) -> None:
    assert _vehicle(parameters).charging_current_parameter() == expected


def test_vehicle_without_the_operation_has_no_field() -> None:
    vehicle = make_vehicle()
    assert vehicle.charging_current_parameter() is None
    vehicle.data["operations"] = [{"name": "startCharging"}]
    assert vehicle.charging_current_parameter() is None


async def test_request_bodies_carry_exactly_one_field() -> None:
    api = SkodaApi(None, "key")
    with patch.object(api, "_request", new=AsyncMock()) as request:
        await api.set_charging_current_level(VIN, "REDUCED")
        await api.set_charging_current_ampere(VIN, 10)
    assert [call.args for call in request.await_args_list] == [
        ("PUT", f"/api/v1/vehicles/{VIN}/charging/current"),
        ("PUT", f"/api/v1/vehicles/{VIN}/charging/current"),
    ]
    assert [call.kwargs for call in request.await_args_list] == [
        {"json": {"chargingCurrent": "REDUCED"}},
        {"json": {"maxChargingCurrentAmpere": 10}},
    ]


async def test_level_vehicle_gets_a_select(hass: HomeAssistant, mock_entry: MockConfigEntry):
    vehicle = _vehicle(["chargingCurrent"], maxChargeCurrentAc="MAXIMUM")
    coordinator = await _setup(hass, mock_entry, vehicle)
    select = _entity(hass, "select", "charging_current")
    assert select is not None
    assert _entity(hass, "number", "charging_current_ampere") is None
    state = hass.states.get(select)
    assert state.state == "MAXIMUM"
    assert state.attributes["options"] == ["MAXIMUM", "REDUCED"]

    with patch(f"{API}.set_charging_current_level", new=AsyncMock()) as command:
        await hass.services.async_call(
            "select", "select_option", {"entity_id": select, "option": "REDUCED"}, blocking=True
        )
    command.assert_awaited_once_with(VIN, "REDUCED")
    state = hass.states.get(select)
    assert state.state == "REDUCED"
    assert state.attributes["pending"] is True
    await coordinator.async_shutdown()


async def test_ampere_vehicle_gets_a_number(hass: HomeAssistant, mock_entry: MockConfigEntry):
    vehicle = _vehicle(["maxChargingCurrentAmpere"], maxChargeCurrentAcAmpere=10)
    coordinator = await _setup(hass, mock_entry, vehicle)
    number = _entity(hass, "number", "charging_current_ampere")
    assert number is not None
    assert _entity(hass, "select", "charging_current") is None
    state = hass.states.get(number)
    assert float(state.state) == 10
    assert state.attributes["unit_of_measurement"] == "A"

    with patch(f"{API}.set_charging_current_ampere", new=AsyncMock()) as command:
        await hass.services.async_call(
            "number", "set_value", {"entity_id": number, "value": 16}, blocking=True
        )
    command.assert_awaited_once_with(VIN, 16)
    state = hass.states.get(number)
    assert float(state.state) == 16
    assert state.attributes["pending"] is True
    await coordinator.async_shutdown()


async def test_no_entity_without_the_operation(hass: HomeAssistant, mock_entry: MockConfigEntry):
    coordinator = await _setup(hass, mock_entry, make_vehicle())
    assert _entity(hass, "select", "charging_current") is None
    assert _entity(hass, "number", "charging_current_ampere") is None
    await coordinator.async_shutdown()


async def test_entity_appears_once_the_vehicle_lists_its_field(
    hass: HomeAssistant, mock_entry: MockConfigEntry
):
    coordinator = await _setup(hass, mock_entry, _vehicle([]))
    assert _entity(hass, "select", "charging_current") is None
    assert _entity(hass, "number", "charging_current_ampere") is None

    listed = _vehicle(["maxChargingCurrentAmpere"], maxChargeCurrentAcAmpere=16)
    with patch(GET, new=AsyncMock(return_value=listed)):
        coordinator._last_fetch.clear()
        await coordinator.async_refresh()
        await hass.async_block_till_done()
    assert float(hass.states.get(_entity(hass, "number", "charging_current_ampere")).state) == 16
    await coordinator.async_shutdown()


async def test_read_only_mode_rejects_the_command(hass: HomeAssistant):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_API_KEY: "key", CONF_VINS: [VIN]},
        options={CONF_READ_ONLY: True},
        unique_id=VIN,
    )
    vehicle = _vehicle(["chargingCurrent"], maxChargeCurrentAc="MAXIMUM")
    coordinator = await _setup(hass, entry, vehicle)
    select = _entity(hass, "select", "charging_current")
    with (
        patch(f"{API}.set_charging_current_level", new=AsyncMock()) as command,
        pytest.raises(HomeAssistantError),
    ):
        await hass.services.async_call(
            "select", "select_option", {"entity_id": select, "option": "REDUCED"}, blocking=True
        )
    command.assert_not_awaited()
    await coordinator.async_shutdown()
