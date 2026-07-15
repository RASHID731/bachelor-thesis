"""
Controlled write-and-observe tester for the Name Tag's 0xbeef characteristic.

Each invocation writes exactly one candidate payload, then watches the badge's
advertisement state for the 0x72 -> 0x73 SCAN_RSP byte flip we observed in
BluetoothPackets.pcapng after a real dispenser event. A flip + physical
LED/beep => the payload was accepted as a "log event" command.

Usage:
    python3 nametag_write_test.py --list           # show candidate payloads
    python3 nametag_write_test.py 01               # write single byte 0x01
    python3 nametag_write_test.py 01 00 00 00      # write 4 bytes
    python3 nametag_write_test.py mac              # write 6-byte dispenser MAC
    python3 nametag_write_test.py mac4             # write last 4 bytes of dispenser MAC

Safety: only one write per run. If the badge stops advertising or behaves
unexpectedly after a write, stop and reassess before trying the next candidate.
"""

import argparse
import asyncio
import sys
from datetime import datetime

from bleak import BleakClient, BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData

NAMETAG_NAME = "Name Tag"
SVC_UUID  = "0000abcd-1212-efde-1523-785fef13d123"
CHR_WRITE = "0000beef-1212-efde-1523-785fef13d123"
CHR_READ  = "0000feeb-1212-efde-1523-785fef13d123"

DISPENSER_MAC = bytes.fromhex("f54796e7e021")  # from pcap, big-endian wire order

# Ordered, lowest-risk-first list of candidate payloads to try.
# Each entry: (key, bytes, rationale)
CANDIDATES = [
    ("01",      b"\x01",                                 "single byte 0x01 — Nordic tutorial pattern: '1 = trigger'"),
    ("00",      b"\x00",                                 "single byte 0x00 — try the 'reset/off' counterpart"),
    ("ff",      b"\xff",                                 "single byte 0xff — try the all-bits-set sentinel"),
    ("0101",    b"\x01\x01",                             "2 bytes: command + arg"),
    ("0100",    b"\x01\x00",                             "2 bytes: command + zero arg"),
    ("01000000",b"\x01\x00\x00\x00",                     "4 bytes: 32-bit little-endian 1 (event count?)"),
    ("mac4",    DISPENSER_MAC[-4:],                      "4 bytes: last 4 of dispenser MAC (96 e7 e0 21)"),
    ("mac",     DISPENSER_MAC,                           "6 bytes: full dispenser MAC (f5 47 96 e7 e0 21)"),
    ("mac_le",  bytes(reversed(DISPENSER_MAC)),          "6 bytes: dispenser MAC little-endian"),
    ("01+mac",  b"\x01" + DISPENSER_MAC,                 "7 bytes: 0x01 then dispenser MAC"),
]

SCAN_BASELINE_S = 4.0
SCAN_POST_S    = 15.0


def ts() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def fmt_bytes(b: bytes) -> str:
    return f"{len(b)}B  hex={b.hex(' ')}"


def parse_payload(args: list[str]) -> bytes:
    """Accept either a candidate key, or a list of hex bytes/words."""
    if len(args) == 1:
        key = args[0].lower()
        for k, payload, _ in CANDIDATES:
            if k == key:
                return payload
        # not a key, try parsing as one hex string
        try:
            return bytes.fromhex(args[0])
        except ValueError:
            pass
    # multiple args -> each is a hex byte/word
    return bytes.fromhex("".join(args))


def list_candidates() -> None:
    print("Candidate payloads (in safe-to-try order):")
    for key, payload, rationale in CANDIDATES:
        print(f"  {key:<10s} {payload.hex(' '):<24s}  {rationale}")


async def find_nametag(requested_addr: str | None = None) -> BLEDevice | None:
    print(f"[{ts()}] Scanning for '{NAMETAG_NAME}'"
          + (f" (target {requested_addr})" if requested_addr else "")
          + "...")
    found: dict[str, tuple[BLEDevice, AdvertisementData]] = {}

    def cb(device: BLEDevice, adv: AdvertisementData):
        name = (adv.local_name or device.name or "").strip()
        if name.lower() == NAMETAG_NAME.lower():
            if device.address not in found:
                print(f"[{ts()}]   candidate: {device.address}  rssi={adv.rssi}")
            found[device.address] = (device, adv)

    async with BleakScanner(cb, scanning_mode="active"):
        await asyncio.sleep(8.0)

    if not found:
        return None
    if requested_addr is not None:
        for addr, (dev, _) in found.items():
            if addr.upper() == requested_addr.upper():
                return dev
        return None
    addr, (dev, _) = max(found.items(), key=lambda kv: kv[1][1].rssi)
    return dev


async def observe(label: str, duration_s: float, target_addr: str) -> dict[str, int]:
    """Collect mfg-data values and their counts over `duration_s`."""
    print(f"[{ts()}] --- {label}: observing {duration_s}s ---")
    counts: dict[str, int] = {}

    def cb(device: BLEDevice, adv: AdvertisementData):
        if device.address != target_addr:
            return
        for cid, data in adv.manufacturer_data.items():
            hex_data = data.hex()
            counts[hex_data] = counts.get(hex_data, 0) + 1

    async with BleakScanner(cb, scanning_mode="active"):
        await asyncio.sleep(duration_s)

    for v, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"[{ts()}]   x{n:>3d}  {v}")
    return counts


def verdict(pre: dict[str, int], post: dict[str, int]) -> None:
    """Print pass/fail based on whether SCAN_RSP byte changed from 0x72."""
    pre_values  = set(pre.keys())
    post_values = set(post.keys())
    new_values  = post_values - pre_values

    print(f"[{ts()}] === VERDICT ===")
    if not new_values:
        print(f"[{ts()}]   No new advertisement values appeared post-write.")
        print(f"[{ts()}]   -> Payload was accepted silently or ignored. No event flip detected.")
        return

    # Look for the specific 0x72 -> 0x73 flip in the SCAN_RSP-derived tail.
    # The combined adv+scan-rsp manufacturer data in our pcap has the SCAN_RSP
    # byte at offset 10 (after the 10-byte ADV_IND payload bf91097ad2b151fe4504).
    flip_seen = False
    for v in new_values:
        # take byte at position 10 (offset 20 in hex) if present
        if len(v) >= 22 and v[:20] == "bf91097ad2b151fe4504":
            tail = v[20:]
            print(f"[{ts()}]   new: tail bytes after baseline = {tail}")
            if tail.startswith("73"):
                flip_seen = True
        else:
            print(f"[{ts()}]   new: {v}")
    if flip_seen:
        print(f"[{ts()}]   >>> 0x72 -> 0x73 FLIP DETECTED. Payload likely accepted as event. <<<")
    else:
        print(f"[{ts()}]   New values appeared but no 0x73 in expected position. Inspect manually.")


async def main() -> int:
    p = argparse.ArgumentParser(description="Probe the Name Tag's 0xbeef write characteristic.")
    p.add_argument("payload", nargs="*",
                   help="Candidate key (e.g. '01', 'mac') or hex bytes (e.g. '01 02 ff').")
    p.add_argument("--list", action="store_true", help="List candidate payloads and exit.")
    p.add_argument("--addr", help="Target a specific badge by its CoreBluetooth UUID.")
    args = p.parse_args()

    if args.list or not args.payload:
        list_candidates()
        if not args.list:
            print("\nProvide a payload to actually try one, e.g.:  python3 nametag_write_test.py 01")
        return 0

    try:
        payload = parse_payload(args.payload)
    except ValueError as e:
        print(f"Could not parse payload: {e}")
        return 1

    print(f"[{ts()}] Payload: {fmt_bytes(payload)}")

    device = await find_nametag(args.addr)
    if device is None:
        if args.addr:
            print(f"[{ts()}] Requested address {args.addr} not found.")
        else:
            print(f"[{ts()}] Name Tag not found. Is it powered and advertising?")
        return 2

    print(f"[{ts()}] Target: {device.address}")
    pre_counts = await observe("PRE-WRITE", SCAN_BASELINE_S, device.address)

    print(f"[{ts()}] Connecting...")
    try:
        async with BleakClient(device, timeout=15.0) as client:
            print(f"[{ts()}] Connected. MTU={client.mtu_size}")
            try:
                before = bytes(await client.read_gatt_char(CHR_READ))
                print(f"[{ts()}]   read 0xfeeb BEFORE write: {fmt_bytes(before)}")
            except Exception as e:
                print(f"[{ts()}]   read 0xfeeb BEFORE failed: {e}")

            print(f"[{ts()}] Writing 0xbeef <- {payload.hex(' ')}")
            try:
                # response=True so we get NACK if the badge rejects it
                await client.write_gatt_char(CHR_WRITE, payload, response=True)
                print(f"[{ts()}]   write returned OK")
            except Exception as e:
                print(f"[{ts()}]   write FAILED: {type(e).__name__}: {e}")
                return 3

            await asyncio.sleep(0.3)
            try:
                after = bytes(await client.read_gatt_char(CHR_READ))
                print(f"[{ts()}]   read 0xfeeb AFTER  write: {fmt_bytes(after)}")
                if 'before' in dir() and before != after:
                    print(f"[{ts()}]   >>> 0xfeeb CHANGED <<<")
            except Exception as e:
                print(f"[{ts()}]   read 0xfeeb AFTER failed: {e}")

            await asyncio.sleep(0.5)
        print(f"[{ts()}] Disconnected.")
    except Exception as e:
        print(f"[{ts()}] Connect/write failed: {type(e).__name__}: {e}")
        return 4

    post_counts = await observe("POST-WRITE", SCAN_POST_S, device.address)
    verdict(pre_counts, post_counts)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
