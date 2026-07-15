"""Broad BLE scan dumping every advertiser. Looks for anything that might be
the DiSH-O-Klin dispenser.

The dispenser was observed acting only as a BLE central (it scans + initiates
connections, never advertises) in the pcap. If that's still true, it won't
show up here at all. But some dispensers advertise a status/config beacon
when idle, so we do a long scan and dump anything unusual.
"""

import asyncio
import sys
from datetime import datetime

from bleak import BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData

SCAN_S = 30.0


def ts() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


async def main() -> int:
    print(f"[{ts()}] Scanning {SCAN_S}s for ALL BLE advertisers...")
    seen: dict[str, tuple[BLEDevice, AdvertisementData, int]] = {}  # addr -> (dev, last_adv, count)

    def cb(device: BLEDevice, adv: AdvertisementData):
        prev = seen.get(device.address)
        count = prev[2] + 1 if prev else 1
        # keep strongest RSSI sample for display
        if prev is None or adv.rssi > prev[1].rssi:
            seen[device.address] = (device, adv, count)
        else:
            seen[device.address] = (prev[0], prev[1], count)

    async with BleakScanner(cb, scanning_mode="active"):
        await asyncio.sleep(SCAN_S)

    print(f"[{ts()}] Found {len(seen)} unique advertisers.\n")

    # Sort by RSSI (strongest first) — dispenser is in the same room as our laptop
    rows = []
    for addr, (dev, adv, count) in seen.items():
        name = (adv.local_name or dev.name or "").strip()
        mfg_parts = []
        for cid, data in adv.manufacturer_data.items():
            mfg_parts.append(f"{cid:#06x}:{data.hex()}")
        mfg = " ".join(mfg_parts)
        svc_uuids = ",".join(adv.service_uuids) if adv.service_uuids else ""
        rows.append((adv.rssi, name, addr, count, mfg, svc_uuids))

    rows.sort(key=lambda r: -r[0])

    print(f"{'RSSI':>5s}  {'Count':>5s}  {'Name':<24s}  {'Address':<40s}  {'Mfg / Service':s}")
    print("-" * 140)
    for rssi, name, addr, count, mfg, svc in rows:
        line = f"{rssi:>5d}  {count:>5d}  {name[:24]:<24s}  {addr:<40s}  {mfg}"
        if svc:
            line += f"  uuids={svc}"
        print(line)

    print("")
    print("Notable: any named or strong-RSSI advertisers near the top of the list are worth examining.")
    print("If a device named 'Dispenser', 'DSP', 'DiSH', 'Klin', 'Swirl' or similar appears, that's likely it.")
    print("If only the two 'Name Tag' entries appear with strong RSSI, the dispenser either is off or never advertises.")

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
