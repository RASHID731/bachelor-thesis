"""
Deep read-only inspection of the Name Tag's 0xfeeb characteristic.

Connects to a specific badge (selected by CoreBluetooth UUID via --addr or by
strongest RSSI by default), reads 0xfeeb N times over T seconds, and shows
which bytes vary across reads. Performs NO writes.

Two badges we've seen so far on this thesis setup:
  F2258843-A0EB-888B-38C8-2DF1B6E53CFB   "target" badge — mfg prefix bf91097a..., 0xfeeb returned 32B of zeros
  82094C0E-15AC-CEDE-9F5E-8F9604E87EFD   "active" badge — mfg prefix e99b8e85..., 0xfeeb returned 28B of state

Usage:
    python3 nametag_inspect.py                                # list candidates, pick strongest
    python3 nametag_inspect.py --list                         # just list, do not connect
    python3 nametag_inspect.py --addr 82094C0E-...            # target the active badge
    python3 nametag_inspect.py --addr 82094C0E-... -n 30 -i 0.5
"""

import argparse
import asyncio
import sys
from datetime import datetime

from bleak import BleakClient, BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData

NAMETAG_NAME = "Name Tag"
CHR_READ  = "0000feeb-1212-efde-1523-785fef13d123"
SCAN_S = 8.0


def ts() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def hexdump(data: bytes, mark_changed: list[int] | None = None) -> str:
    parts = []
    for i, b in enumerate(data):
        token = f"{b:02x}"
        if mark_changed and i in mark_changed:
            token = f"\x1b[33m{token}\x1b[0m"   # yellow = changed since last read
        parts.append(token)
    return " ".join(parts)


async def discover_nametags(scan_s: float) -> dict[str, tuple[BLEDevice, AdvertisementData]]:
    print(f"[{ts()}] Scanning {scan_s}s for all 'Name Tag' advertisers...")
    found: dict[str, tuple[BLEDevice, AdvertisementData]] = {}

    def cb(device: BLEDevice, adv: AdvertisementData):
        name = (adv.local_name or device.name or "").strip()
        if name.lower() == NAMETAG_NAME.lower():
            # Keep the strongest-RSSI sighting so we have fresh data to print.
            prev = found.get(device.address)
            if prev is None or adv.rssi > prev[1].rssi:
                found[device.address] = (device, adv)

    # Multi-pass union scan: macOS CoreBluetooth coalesces duplicate adverts, so a
    # single window can miss a badge it has cached. Splitting the budget into
    # shorter passes re-arms first-discovery and catches both nearby badges
    # (same rationale as nametag_lib.scan_nametags).
    n_passes = max(2, round(scan_s / 3.0))
    for _ in range(n_passes):
        async with BleakScanner(cb, scanning_mode="active"):
            await asyncio.sleep(scan_s / n_passes)

    return found


def print_candidates(found: dict[str, tuple[BLEDevice, AdvertisementData]]) -> None:
    if not found:
        print(f"[{ts()}]   (none found)")
        return
    for addr, (dev, adv) in sorted(found.items(), key=lambda kv: -kv[1][1].rssi):
        mfg = ""
        for cid, data in adv.manufacturer_data.items():
            mfg = f"mfg[{cid:#06x}]={data.hex()}"
        print(f"[{ts()}]   {addr}  rssi={adv.rssi:>4d}  {mfg}")


def select_target(
    found: dict[str, tuple[BLEDevice, AdvertisementData]],
    requested_addr: str | None,
) -> BLEDevice | None:
    if not found:
        return None
    if requested_addr is None:
        # strongest RSSI
        addr, (dev, _) = max(found.items(), key=lambda kv: kv[1][1].rssi)
        return dev
    requested_addr = requested_addr.upper()
    for addr, (dev, _) in found.items():
        if addr.upper() == requested_addr:
            return dev
    return None


async def monitor_feeb(client: BleakClient, n: int, interval_s: float) -> None:
    print(f"[{ts()}] --- Monitoring 0xfeeb: {n} reads at {interval_s:g}s intervals ---")
    prev: bytes | None = None
    all_reads: list[bytes] = []

    for i in range(1, n + 1):
        try:
            data = bytes(await client.read_gatt_char(CHR_READ))
        except Exception as e:
            print(f"[{ts()}]   read#{i} failed: {type(e).__name__}: {e}")
            return
        all_reads.append(data)
        changed = []
        if prev is not None and len(prev) == len(data):
            changed = [j for j in range(len(data)) if prev[j] != data[j]]
        marker = f"  (changed: {len(changed)} bytes at {changed})" if changed else ""
        print(f"[{ts()}]   read#{i:<2d} ({len(data)}B): {hexdump(data, changed)}{marker}")
        prev = data
        if i < n:
            await asyncio.sleep(interval_s)

    if not all_reads:
        return

    # Aggregate: which byte positions ever varied across all reads?
    print(f"[{ts()}] --- Aggregate variability over {len(all_reads)} reads ---")
    min_len = min(len(r) for r in all_reads)
    max_len = max(len(r) for r in all_reads)
    if min_len != max_len:
        print(f"[{ts()}]   read length varied: min={min_len} max={max_len}")
    varying = []
    for j in range(min_len):
        values = {r[j] for r in all_reads}
        if len(values) > 1:
            varying.append((j, sorted(values)))
    if not varying:
        print(f"[{ts()}]   no byte position varied across reads — buffer is static.")
    else:
        for pos, vals in varying:
            vals_str = " ".join(f"{v:02x}" for v in vals)
            print(f"[{ts()}]   byte {pos:>2d}: {len(vals)} distinct values  ({vals_str})")


async def main() -> int:
    p = argparse.ArgumentParser(description="Read-only inspector for Name Tag 0xfeeb.")
    p.add_argument("--addr", help="Target a specific badge by its CoreBluetooth UUID.")
    p.add_argument("--list", action="store_true", help="List Name Tag advertisers and exit.")
    p.add_argument("-n", "--reads", type=int, default=20,
                   help="Number of 0xfeeb reads (default 20).")
    p.add_argument("-i", "--interval", type=float, default=0.5,
                   help="Seconds between reads (default 0.5).")
    p.add_argument("--scan", type=float, default=SCAN_S,
                   help="Seconds to scan before connecting (default %(default)s).")
    args = p.parse_args()

    found = await discover_nametags(args.scan)
    print(f"[{ts()}] Candidates:")
    print_candidates(found)

    if args.list:
        return 0

    device = select_target(found, args.addr)
    if device is None:
        if args.addr:
            print(f"[{ts()}] Requested address {args.addr} not found among candidates.")
        else:
            print(f"[{ts()}] No Name Tag found.")
        return 1

    print(f"[{ts()}] Connecting to {device.address}...")
    try:
        async with BleakClient(device, timeout=15.0) as client:
            print(f"[{ts()}] Connected. MTU={client.mtu_size}")
            await monitor_feeb(client, args.reads, args.interval)
    except Exception as e:
        print(f"[{ts()}] Connect failed: {type(e).__name__}: {e}")
        return 2
    print(f"[{ts()}] Disconnected.")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
