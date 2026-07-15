# Nametag spoofer prototype

Goal: trigger fake sanitisation events on a DiSH-O-Klin nametag from a laptop
so the fraud-detection Isolation Forest has labelled adversarial data to score.

## Setup (macOS)

```bash
cd Prototype/spoofer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

macOS will prompt for Bluetooth permission for your terminal/IDE the first
time you run a Bleak script. System Settings -> Privacy & Security ->
Bluetooth -> enable for Terminal (or whichever app launches Python).

Note: on macOS, `BleakClient` does not accept the raw BD_ADDR
`F3:9D:54:61:DA:B2`. CoreBluetooth assigns an opaque UUID per peripheral, and
that is what Bleak surfaces as `device.address`. The probe script resolves
the device by its advertised name `"Name Tag"`.

## Scripts

### `nametag_probe.py`

One-shot experiment that decides between two hypotheses about how the
nametag logs an event:

* **A.** Receiving a `CONNECT_IND` from a recognised dispenser is itself the
  event. No GATT write required.
* **B.** A specific GATT write after the connection is what writes the log
  entry. The bit-flip in the nametag's `SCAN_RSP` (`0x72` -> `0x73`) seen in
  `BluetoothPackets.pcapng` is a side-effect of that write.

The script:

1. Scans for `Name Tag`.
2. Observes its advertisement baseline for 4 s.
3. Connects, enumerates services + characteristics (no writes, no
   notifications), holds the connection for 3 s, then disconnects.
4. Observes advertisements for 10 s after disconnect.

While it runs, watch the physical nametag (LED / beep) and compare the
adverts before vs after the connection in the script output. If the nametag
reacts and/or its `SCAN_RSP`-like manufacturer data changes, hypothesis A
holds and we have the spoofer. Otherwise the GATT dump tells us which
characteristic to target next.
