"""Heating circuit 2 (zone 2 / Hc2) helpers for the multiMATIC VRC 700 (15.700.csv).

The VRC 700 exposes a second heating circuit through the very same b5 24 register
layout as circuit 1; only the instance byte differs (``Z1*``/``Hc1*`` -> ``Z2*``/``Hc2*``).
Instead of duplicating every entity description by hand, the Zone 2 entities are
derived from the existing Zone 1 / Hc1 descriptions with :func:`make_zone2_description`.

All Zone 2 entities are *disabled by default* (the message definitions only exist in
``15.700.csv``). They are enabled automatically once the controller proves that a
second circuit is configured (see ``SaunierGeniaCoordinator``), and while they are
disabled they generate no bus traffic.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Any, TypeVar

# Message-name prefixes of heating circuit 2 in 15.700.csv
ZONE2_MESSAGE_PREFIXES: tuple[str, ...] = ("Z2", "Hc2")

_ZONE1_MESSAGE_RE = re.compile(r"^(Z|Hc)1")
_ZONE1_KEY_RE = re.compile(r"^(z|hc)1_")

# Markers that identify Zone 2 entities in the entity registry (unique_id contains one of them)
ZONE2_UNIQUE_ID_MARKERS: tuple[str, ...] = ("_z2", "_hc2", "climate_zone_2")

# Read-only/state registers that change at runtime. Polled on demand (live poll) while the
# corresponding entity is enabled. Every other Zone 2 register is a configuration value and
# is polled slowly (startup + every 6 h) while its entity is enabled.
ZONE2_LIVE_MESSAGES: frozenset[str] = frozenset(
    {
        "Z2RoomTemp",
        "Z2RoomHumidity",
        "Z2ActualRoomTempDesired",
        "Z2OpMode",
        "Z2OpModeCooling",
        "Z2SFMode",
        "Z2Status",
        "Z2HeatingState",
        "Z2TimeSlotActive",
        "Z2CoolingTimeSlotActive",
        "Z2QuickVetoEndTime",
        "Z2QuickVetoEndDate",
        "Z2ValveStatus",
        "Hc2FlowTemp",
        "Hc2ActualFlowTempDesired",
        "Hc2PumpStatus",
        "Hc2Status",
        "Hc2MixerMovement",
        "Hc2HeatCurveAdaption",
    }
)

# Messages that prove a second heating circuit is installed and answering on the bus.
ZONE2_PROBE_MESSAGES: tuple[str, ...] = ("Hc2CircuitType", "Z2RoomTemp")

# Hc2CircuitType values meaning "no second circuit configured"
ZONE2_INACTIVE_CIRCUIT_TYPES: frozenset[str] = frozenset({"inactive", "0"})

_D = TypeVar("_D")


def is_zone2_message(message: str) -> bool:
    """Return True if an eBUS message name belongs to heating circuit 2."""
    return message.startswith(ZONE2_MESSAGE_PREFIXES)


def zone2_message(message: str) -> str:
    """Map a Zone 1 / Hc1 message name to its Zone 2 / Hc2 counterpart."""
    return _ZONE1_MESSAGE_RE.sub(lambda m: f"{m.group(1)}2", message, count=1)


def zone2_key(key: str) -> str:
    """Map a Zone 1 / Hc1 entity key (``z1_*``/``hc1_*``) to the Zone 2 key."""
    return _ZONE1_KEY_RE.sub(lambda m: f"{m.group(1)}2_", key, count=1)


def make_zone2_description(description: _D, **overrides: Any) -> _D:
    """Clone a Zone 1 / Hc1 entity description for heating circuit 2.

    Key, translation key and eBUS message are mapped to the Zone 2 names and the
    entity is disabled by default (enabled automatically when circuit 2 is detected).
    """
    message = zone2_message(getattr(description, "message"))  # noqa: B009
    key = zone2_key(getattr(description, "key"))  # noqa: B009
    translation_key = getattr(description, "translation_key", None)
    values: dict[str, Any] = {
        "key": key,
        "translation_key": zone2_key(translation_key) if translation_key else key,
        "message": message,
        "entity_registry_enabled_default": False,
    }
    values.update(overrides)
    return dataclasses.replace(description, **values)  # type: ignore[type-var]
