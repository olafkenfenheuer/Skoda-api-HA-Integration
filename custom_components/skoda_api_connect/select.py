"""Select platform for the Škoda API Connect integration."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import SkodaVehicle
from .const import CHARGING_CURRENT_LEVEL, CHARGING_CURRENT_LEVELS
from .coordinator import Expectation, SkodaConfigEntry, SkodaDataUpdateCoordinator
from .entity import SkodaProfileEntity, SkodaVehicleEntity


def _has_charge_modes(vehicle: SkodaVehicle) -> bool:
    return bool(vehicle.get("charging", "settings", "availableChargeModes"))


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SkodaConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Škoda API Connect charge mode select from a config entry."""
    coordinator = entry.runtime_data
    has_charge_mode: set[str] = set()
    has_charging_current: set[str] = set()
    entities: list[SelectEntity] = []
    for vin, vehicle in coordinator.data.vehicles.items():
        if vehicle.charging_current_parameter() == CHARGING_CURRENT_LEVEL:
            entities.append(SkodaChargingCurrentSelect(coordinator, vin))
            has_charging_current.add(vin)
        if _has_charge_modes(vehicle):
            entities.append(SkodaChargeModeSelect(coordinator, vin))
            has_charge_mode.add(vin)
        if vehicle.lists("updateChargingProfile"):
            entities.extend(
                SkodaProfileMaxCurrentSelect(
                    coordinator, vin, profile["id"], str(profile.get("name") or profile["id"])
                )
                for profile in vehicle.charging_profiles()
            )
    async_add_entities(entities)

    def _add_charge_mode_select_once_reported() -> None:
        """Add the charge mode select once the vehicle reports available charge modes again.

        `_has_charge_modes` is otherwise only checked once above: the vehicle can temporarily
        stop reporting `availableChargeModes` (seen empty for a while), which would leave the
        entity missing - and any previous state stuck as unavailable - even once it reports
        charge modes again, unless checked again here.
        """
        new_entities: list[SelectEntity] = []
        for vin, vehicle in coordinator.data.vehicles.items():
            if vin not in has_charge_mode and _has_charge_modes(vehicle):
                new_entities.append(SkodaChargeModeSelect(coordinator, vin))
                has_charge_mode.add(vin)
            # The vehicle lists the field of setChargingCurrent only once it reports its
            # charging settings, which can be later than the first poll.
            if (
                vin not in has_charging_current
                and vehicle.charging_current_parameter() == CHARGING_CURRENT_LEVEL
            ):
                new_entities.append(SkodaChargingCurrentSelect(coordinator, vin))
                has_charging_current.add(vin)
        if new_entities:
            async_add_entities(new_entities)

    entry.async_on_unload(coordinator.async_add_listener(_add_charge_mode_select_once_reported))


class SkodaChargeModeSelect(SkodaVehicleEntity, SelectEntity):
    """Represents the preferred charge mode (e.g. MANUAL, TIMER)."""

    _attr_translation_key = "charge_mode"
    _expected_key = "charge_mode"

    def __init__(self, coordinator: SkodaDataUpdateCoordinator, vin: str) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, vin)
        self._attr_unique_id = f"{vin}_charge_mode"

    @property
    def options(self) -> list[str]:
        """Return the charge modes the vehicle offers."""
        return list(self.vehicle.get("charging", "settings", "availableChargeModes") or [])

    @property
    def current_option(self) -> str | None:
        """Return the active charge mode."""
        if (expected := self._expected()) is not None:
            return expected
        return self.vehicle.get("charging", "settings", "preferredChargeMode")

    async def async_select_option(self, option: str) -> None:
        """Change the charge mode."""
        await self.coordinator.async_command(
            self.vin,
            self.coordinator.api.set_charge_mode(self.vin, option),
            Expectation("charge_mode", option, "charging"),
        )


class SkodaChargingCurrentSelect(SkodaVehicleEntity, SelectEntity):
    """The charging current of the vehicle as a level (MAXIMUM or REDUCED).

    Only for vehicles whose ``setChargingCurrent`` operation takes the ``chargingCurrent``
    field; vehicles that take an ampere value get a number entity instead.
    """

    _attr_translation_key = "charging_current"
    _expected_key = "charging_current"

    def __init__(self, coordinator: SkodaDataUpdateCoordinator, vin: str) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, vin)
        self._attr_unique_id = f"{vin}_charging_current"

    @property
    def _reported(self) -> str | None:
        value = self.vehicle.get("charging", "settings", "maxChargeCurrentAc")
        return value if isinstance(value, str) else None

    @property
    def options(self) -> list[str]:
        """Return the known levels, plus the current one if the vehicle reports another."""
        current = self.current_option
        if current is not None and current not in CHARGING_CURRENT_LEVELS:
            return [*CHARGING_CURRENT_LEVELS, current]
        return list(CHARGING_CURRENT_LEVELS)

    @property
    def current_option(self) -> str | None:
        """Return the active charging current level."""
        if (expected := self._expected()) is not None:
            return expected
        return self._reported

    async def async_select_option(self, option: str) -> None:
        """Change the charging current level."""
        await self.coordinator.async_command(
            self.vin,
            self.coordinator.api.set_charging_current_level(self.vin, option),
            Expectation("charging_current", option, "charging"),
        )


class SkodaProfileMaxCurrentSelect(SkodaProfileEntity, SelectEntity):
    """The maximum charging current of a charging profile (saved charging location)."""

    _attr_translation_key = "profile_max_current"
    _key = "max_current"
    _setting = ("maxChargingCurrent",)
    _attr_options = ["MAXIMUM", "REDUCED"]

    @property
    def options(self) -> list[str]:
        """Return the known values, plus the current one if the vehicle reports another."""
        current = self._value
        if isinstance(current, str) and current not in self._attr_options:
            return [*self._attr_options, current]
        return self._attr_options

    @property
    def current_option(self) -> str | None:
        """Return the maximum charging current of the profile."""
        value = self._value
        return value if isinstance(value, str) else None

    async def async_select_option(self, option: str) -> None:
        """Change the maximum charging current of the profile."""
        await self._async_set(option)
