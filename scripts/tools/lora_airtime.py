#!/usr/bin/env python3
"""

LoRa airtime calculation.

"""

from __future__ import annotations

import math
from typing import Any


def lora_airtime_seconds(params: dict[str, Any]) -> float:
    """
    Return the theoretical LoRa airtime in seconds.

    Expected keys:
    - payload_bytes: int
    - sf: int
    - bw_hz or bw_khz: float
    - cr_denominator: int
    - preamble_length: int
    - crc_enabled: bool
    - implicit_header: bool
    - low_data_rate_optimize: bool | None

    Missing optional keys default to the common LoRa explicit-header settings.
    """

    payload_bytes = int(params["payload_bytes"])
    spreading_factor = int(params["sf"])
    bandwidth_hz = float(params["bw_khz"]) * 1000.0
    coding_rate_denominator = int(params["cr_denominator"])
    preamble_length = int(params["preamble_length"])
    crc_enabled = bool(params.get("crc_enabled", True))
    implicit_header = bool(params.get("implicit_header", False))
    low_data_rate_optimize = params.get("low_data_rate_optimize")

    symbol_time_s = (2**spreading_factor) / bandwidth_hz
    if low_data_rate_optimize is None:
        low_data_rate_optimize = symbol_time_s > 0.016

    crc_term = 16 if crc_enabled else 0
    header_term = 20 if implicit_header else 0
    de_term = 1 if low_data_rate_optimize else 0

    payload_numerator = (
        8 * payload_bytes - 4 * spreading_factor + 28 + crc_term - header_term
    )
    payload_denominator = 4 * (spreading_factor - 2 * de_term)
    payload_symbol_groups = math.ceil(payload_numerator / payload_denominator)
    payload_symbols = 8 + max(payload_symbol_groups * coding_rate_denominator, 0)

    airtime_s = (preamble_length + 4.25 + payload_symbols) * symbol_time_s
    params["airtime_s"] = airtime_s
    return airtime_s


def main() -> int:
    scenarios: list[dict[str, Any]] = [
        {
            "name": "cage_de_faraday",
            "payload_bytes": 85,
            "sf": 12,
            "bw_khz": 62.5,
            "cr_denominator": 8,  # LoRa coding rate = 4 / cr_denominator
            "preamble_length": 12,
            "crc_enabled": True,
            "implicit_header": False,
            "low_data_rate_optimize": None,
            "lora_measured_airtime_seconds": 30.1,
        },
        {
            "name": "lora_profile_fast",
            "payload_bytes": 85,
            "sf": 5,
            "bw_khz": 500.0,
            "cr_denominator": 4,  # LoRa coding rate = 4 / cr_denominator (4/4 = 1 = no coding)
            "preamble_length": 8,
            "crc_enabled": True,
            "implicit_header": False,
            "low_data_rate_optimize": None,
            "lora_measured_airtime_seconds": float("NaN"),
        },
    ]

    for scenario in scenarios:
        lora_airtime_seconds(scenario)
        print(
            f"\nScenario:            {scenario['name']}"
            f"\nPayload:             {scenario['payload_bytes']} bytes"
            f"\nTheoretical airtime: {scenario['airtime_s']:.3g} s"
            f"\nMeasured airtime:    {scenario.get('lora_measured_airtime_seconds'):.3g} s"
        )

    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as _e:
        raise (SystemExit(_e))
