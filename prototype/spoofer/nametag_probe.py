"""
Empirical probe: does a bare BLE connect to the nametag trigger an event,
or is a follow-up GATT write required?

Procedure:
    1. Scan and locate the nametag (by name "Name Tag", advertised MAC
       f3:9d:54:61:da:b2 on the sniffer side; on macOS BleakClient takes a
       CoreBluetooth UUID, so we resolve via BleakScanner).
    2. Record baseline advertisement payload (manufacturer data + scan response).
    3. Connect. Do NOT write to any characteristic. Enumerate the GATT table
       for documentation purposes only.
    4. Disconnect.
    5. Re-scan and see whether the nametag's advertisement state changed
       (the pcap analysis showed its SCAN_RSP first byte flipped 0x72 -> 0x73
       for ~6 s after the real dispenser's CONNECT_IND).
    6. While the script is running, observe the physical nametag for any
       LED/beep that would indicate an event was registered.

If step 5 sees the same 0x72 -> 0x73 flip and the nametag reacts physically,
the CONNECT_IND alone triggers the event log (Hypothesis A) and the spoofer
is essentially this script in a loop.

If neither happens, a GATT write is needed (Hypothesis B); the dumped service
table will tell us which characteristic the dispenser likely writes to.
"""

import asyncio
import sys
from datetime import datetime

from bleak import BleakClient, BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData

NAMETAG_NAME = "Name Tag"
NAMETAG_ADDR_HINT = "F3:9D:54:61:DA:B2"  # macOS reports a CB UUID, not this MAC

# Discovered GATT layout (Swirl Networks vendor service):
SVC_UUID = "0000abcd-1212-efde-1523-785fef13d123"
CHR_WRITE = "0000beef-1212-efde-1523-785fef13d123"   # we do NOT write yet
CHR_READ  = "0000feeb-1212-efde-1523-785fef13d123"   # read this for state info

# Standard Bluetooth SIG Device Information Service (0x180A) characteristics.
# Reading these is harmless and often reveals vendor/model/firmware -> protocol.
DIS_SERVICE = "0000180a-0000-1000-8000-00805f9b34fb"
DIS_CHARS = {
    "Manufacturer Name":  "00002a29-0000-1000-8000-00805f9b34fb",
    "Model Number":       "00002a24-0000-1000-8000-00805f9b34fb",
    "Serial Number":      "00002a25-0000-1000-8000-00805f9b34fb",
    "Hardware Revision":  "00002a27-0000-1000-8000-00805f9b34fb",
    "Firmware Revision":  "00002a26-0000-1000-8000-00805f9b34fb",
    "Software Revision":  "00002a28-0000-1000-8000-00805f9b34fb",
    "System ID":          "00002a23-0000-1000-8000-00805f9b34fb",
    "PnP ID":             "00002a50-0000-1000-8000-00805f9b34fb",
}

SCAN_TIMEOUT_S = 8.0
HOLD_CONNECTED_S = 3.0
POST_SCAN_S = 10.0


def ts() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def fmt_adv(adv: AdvertisementData) -> str:
    parts = [f"rssi={adv.rssi}"]
    if adv.local_name:
        parts.append(f"name={adv.local_name!r}")
    if adv.manufacturer_data:
        for cid, data in adv.manufacturer_data.items():
            parts.append(f"mfg[{cid:#06x}]={data.hex()}")
    if adv.service_data:
        for uuid, data in adv.service_data.items():
            parts.append(f"svc[{uuid}]={data.hex()}")
    if adv.service_uuids:
        parts.append(f"uuids={adv.service_uuids}")
    return " ".join(parts)


async def find_nametag() -> BLEDevice | None:
    print(f"[{ts()}] Scanning {SCAN_TIMEOUT_S}s for '{NAMETAG_NAME}'...")
    found: dict[str, tuple[BLEDevice, AdvertisementData]] = {}

    def cb(device: BLEDevice, adv: AdvertisementData):
        name = (adv.local_name or device.name or "").strip()
        if name.lower() == NAMETAG_NAME.lower():
            found[device.address] = (device, adv)
            print(f"[{ts()}]   match: {device.address}  {fmt_adv(adv)}")

    async with BleakScanner(cb, scanning_mode="active"):
        await asyncio.sleep(SCAN_TIMEOUT_S)

    if not found:
        return None
    # pick strongest RSSI if multiple
    addr, (dev, _) = max(found.items(), key=lambda kv: kv[1][1].rssi)
    return dev


async def observe_adv(label: str, duration_s: float, target_addr: str) -> None:
    """Print every advertisement from the target for `duration_s` seconds."""
    print(f"[{ts()}] --- {label}: observing adverts for {duration_s}s ---")
    seen = 0

    def cb(device: BLEDevice, adv: AdvertisementData):
        nonlocal seen
        if device.address != target_addr:
            return
        seen += 1
        print(f"[{ts()}]   {fmt_adv(adv)}")

    async with BleakScanner(cb, scanning_mode="active"):
        await asyncio.sleep(duration_s)
    print(f"[{ts()}]   ({seen} adverts captured)")


async def dump_gatt(client: BleakClient) -> None:
    print(f"[{ts()}] --- GATT table ---")
    for svc in client.services:
        print(f"[{ts()}]   Service {svc.uuid}  ({svc.description})")
        for ch in svc.characteristics:
            props = ",".join(ch.properties)
            print(f"[{ts()}]     Char {ch.uuid}  [{props}]  ({ch.description})")
            for d in ch.descriptors:
                print(f"[{ts()}]       Desc {d.uuid}")


def fmt_bytes(b: bytes) -> str:
    hex_str = b.hex(" ")
    ascii_str = "".join(chr(c) if 32 <= c < 127 else "." for c in b)
    return f"{len(b)}B  hex={hex_str}  ascii={ascii_str!r}"


async def read_feeb(client: BleakClient) -> None:
    """Read the 0xfeeb characteristic. Read-only, side-effect-free in principle."""
    print(f"[{ts()}] --- Reading 0xfeeb (3x to spot rolling/changing bytes) ---")
    for i in range(3):
        try:
            data = await client.read_gatt_char(CHR_READ)
            print(f"[{ts()}]   read#{i + 1}: {fmt_bytes(bytes(data))}")
        except Exception as e:
            print(f"[{ts()}]   read#{i + 1} failed: {type(e).__name__}: {e}")
            return
        await asyncio.sleep(0.5)


async def read_device_info(client: BleakClient) -> None:
    """Try reading Bluetooth SIG Device Information Service characteristics.

    DIS may not be advertised in the GATT table from CoreBluetooth's view
    (Generic Access is often hidden), so we attempt each char by UUID directly
    and report whatever the device returns.
    """
    print(f"[{ts()}] --- Device Information Service (0x180A) ---")
    any_hit = False
    for label, uuid in DIS_CHARS.items():
        try:
            data = await client.read_gatt_char(uuid)
        except Exception as e:
            print(f"[{ts()}]   {label:<18s}: -- ({type(e).__name__})")
            continue
        any_hit = True
        b = bytes(data)
        # DIS strings are UTF-8; binary chars (System ID, PnP ID) we keep as hex.
        try:
            decoded = b.decode("utf-8")
            printable = all(c.isprintable() or c in "\r\n\t" for c in decoded)
        except UnicodeDecodeError:
            decoded, printable = None, False
        if printable and decoded:
            print(f"[{ts()}]   {label:<18s}: {decoded!r}  ({fmt_bytes(b)})")
        else:
            print(f"[{ts()}]   {label:<18s}: {fmt_bytes(b)}")
    if not any_hit:
        print(f"[{ts()}]   (no DIS characteristics readable)")


async def main() -> int:
    device = await find_nametag()
    if device is None:
        print(f"[{ts()}] Name Tag not found. Is it powered and advertising?")
        print(f"[{ts()}] Tip: original BD_ADDR per sniffer was {NAMETAG_ADDR_HINT}")
        return 1

    print(f"[{ts()}] Selected: {device.address}  ({device.name!r})")
    await observe_adv("PRE-CONNECT", 4.0, device.address)

    print(f"[{ts()}] Connecting (this is the CONNECT_IND we're testing)...")
    try:
        async with BleakClient(device, timeout=15.0) as client:
            print(f"[{ts()}] Connected. MTU={client.mtu_size}")
            await dump_gatt(client)
            await read_device_info(client)
            await read_feeb(client)
            print(f"[{ts()}] Holding connection for {HOLD_CONNECTED_S}s (no writes)...")
            await asyncio.sleep(HOLD_CONNECTED_S)
        print(f"[{ts()}] Disconnected.")
    except Exception as e:
        print(f"[{ts()}] Connect/discover failed: {type(e).__name__}: {e}")
        return 2

    # Watch what the nametag broadcasts immediately after the bare connect.
    await observe_adv("POST-CONNECT", POST_SCAN_S, device.address)

    print(f"[{ts()}] Done. Check: did the nametag beep/blink, and did manufacturer-data "
          f"or scan-response change vs PRE-CONNECT?")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
