"""
Drain the name_tag's booking-record flash queue, tally records by origin.

Per ble_svc_name_tag.c:
    - CMD_RD_BOOKING_RECORD (0xA2) loads queue head into tx_buf (no pop)
    - CMD_DEL_BOOKING_RECORD (0xA3) pops the head, loads the next into tx_buf
    - 0xFEEB read returns whatever's in tx_buf

Record layout in tx_buf (32 bytes):
    [0..3]   timestamp (big-endian)
    [4..11]  dispenser_id
    [12]     dispenser_batt_lvl
    [13..14] dispenser_config_version
    [15..18] dispenser_buildversion (build > 542 enables [28..31])
    [19]     dispenser_status
    [20..27] name_tag's own FICR DEVICEID
    [28..29] dispenser_batt_voltage_mv (only if build > 542)
    [30..31] dispenser_anon_bookings_count (only if build > 542)

Markers we recognise:
    deadbeefdeadbeef at [4..11]   -> our CMD_WR_BOOKING_RECORD spoof
    00 00 00 00 00 00 de ad at [4..11]  -> our CMD_SET_USER pseudo-record
    anything else (e.g. 31a8b95bd9955dd2)  -> pre-existing legitimate booking

THIS IS DESTRUCTIVE — every record popped is deleted from the badge.
"""

import argparse
import asyncio
import sys

from bleak import BleakClient

# Protocol constants + scan/classify primitives come from nametag_lib.py.
from nametag_lib import (
    CHR_WRITE,
    CHR_READ,
    CMD_RD_BOOKING,
    CMD_DEL_BOOKING,
    ts,
    classify,
    find_nametag,
)

# This CLI's own conservative drain cap. nametag_lib.MAX_DRAIN (used by the web
# Verify tool) is higher; kept local so the command-line default stays 200.
MAX_DRAIN = 200   # safety cap


async def find_target(addr: str):
    print(f"[{ts()}] Scanning for {addr}...")
    return await find_nametag(addr, scan_s=15.0)


async def drain(client: BleakClient, max_records: int) -> dict:
    tally: dict[str, int] = {}
    print(f"[{ts()}] CMD_RD_BOOKING -> read head")
    await client.write_gatt_char(CHR_WRITE, bytes([CMD_RD_BOOKING]), response=True)
    await asyncio.sleep(0.15)

    for i in range(1, max_records + 1):
        try:
            buf = bytes(await client.read_gatt_char(CHR_READ))
        except Exception as e:
            print(f"[{ts()}]   read failed: {e}")
            break

        kind = classify(buf)
        tally[kind] = tally.get(kind, 0) + 1
        print(f"[{ts()}]   #{i:>3d}: {kind:<32s}  {buf.hex(' ')}")

        if kind == "empty":
            # Don't pop empty buffers.
            break

        # Pop: CMD_DEL_BOOKING_RECORD also loads the next record into tx_buf
        try:
            await client.write_gatt_char(CHR_WRITE, bytes([CMD_DEL_BOOKING]), response=True)
            await asyncio.sleep(0.12)
        except Exception as e:
            print(f"[{ts()}]   del failed: {e}")
            break

    return tally


async def main() -> int:
    p = argparse.ArgumentParser(description="Drain and classify name_tag booking records.")
    p.add_argument("--addr", required=True, help="Badge CoreBluetooth UUID.")
    p.add_argument("--max", type=int, default=MAX_DRAIN, help=f"Max records to drain (default {MAX_DRAIN}).")
    p.add_argument("--peek", action="store_true",
                   help="Non-destructive: read the queue HEAD only, do not pop anything.")
    args = p.parse_args()

    device = await find_target(args.addr)
    if device is None:
        print(f"[{ts()}] Badge not found.")
        return 1

    print(f"[{ts()}] Connecting to {device.address}...")
    try:
        async with BleakClient(device, timeout=15.0) as client:
            if args.peek:
                print(f"[{ts()}] Peek: reading queue head (no pop).")
                await client.write_gatt_char(CHR_WRITE, bytes([CMD_RD_BOOKING]), response=True)
                await asyncio.sleep(0.15)
                buf = bytes(await client.read_gatt_char(CHR_READ))
                kind = classify(buf)
                print(f"[{ts()}] Head: {kind}")
                print(f"[{ts()}]   raw: {buf.hex(' ')}")
                if kind == "empty":
                    print(f"[{ts()}]   queue is empty.")
                return 0
            print(f"[{ts()}] Connected. Draining up to {args.max} records.")
            tally = await drain(client, args.max)
    except Exception as e:
        print(f"[{ts()}] Connect/drain failed: {type(e).__name__}: {e}")
        return 2

    total = sum(tally.values())
    print()
    print(f"[{ts()}] === Drain complete: {total} reads ===")
    for k in sorted(tally.keys()):
        print(f"[{ts()}]   {tally[k]:>4d}  {k}")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
