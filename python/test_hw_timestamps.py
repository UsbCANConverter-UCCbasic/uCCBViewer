"""Hardware test: reception time from the converter's timer ('Z1', uLC 3.10+).

Two uLC converters on one powered LIN bus. The MASTER port runs a schedule of
two frames every 100 ms; the MONITOR port is opened with the viewer's USBtin
layer. Checks:
  - the viewer turns on 'Z1' and every received frame carries hw_ms;
  - periods from rx_millis (converter timer) stay within the master's own
    1 ms scheduling tick plus the 1 ms stamp resolution (2 ms spread), and are
    printed next to the PC arrival times for comparison;
  - closing the channel sends 'Z0': the next frame lines have no timestamp.

Usage:  python test_hw_timestamps.py MASTER_PORT MONITOR_PORT
"""
import statistics
import sys
import time

import serial

from uccbviewer.usbtin import USBtin, OpenMode, HW_TS_WRAP_MS

GG = 100000  # rate parameter the viewer uses for 19200 baud LIN


def periods(ts):
    return [b - a for a, b in zip(ts, ts[1:])]


def main(master_port, monitor_port):
    m = serial.Serial(master_port, timeout=0.2)

    def cmd(line):
        m.write(line.encode() + b"\r")
        time.sleep(0.08)
        return m.read(500)

    for line in ("r2ff0", "C", "S1", "O", "T00A643001A5", "T00B643002BEEF"):
        cmd(line)

    tin = USBtin()
    tin.connect(monitor_port)
    assert tin.get_firmware_version() >= "030A", tin.get_firmware_version()
    got = []
    tin.add_message_listener(lambda msg: got.append((msg, time.time() * 1000.0)))
    tin.open_can_channel(GG, OpenMode.LOOPBACK)          # monitor 'l'
    assert tin.hw_timestamps, "viewer did not enable Z1"
    cmd("r1ff0")
    time.sleep(5)
    tin.close_can_channel()
    tin.disconnect()
    cmd("r2ff0")

    ok = True
    for fid in (0x0A, 0x0B):
        frames = [(msg, arr) for msg, arr in got if msg.get_id() == fid]
        if not frames:
            print("FAIL no frames for id 0x%02X" % fid)
            ok = False
            continue
        if any(msg.hw_ms is None for msg, _ in frames):
            print("FAIL id 0x%02X: frame without converter timestamp" % fid)
            ok = False
        hw = periods([msg.rx_millis for msg, _ in frames])
        pc = periods([arr for _, arr in frames])
        hw_spread = max(hw) - min(hw)
        pc_spread = max(pc) - min(pc)
        print("id 0x%02X  n=%d  converter timer: median %.1f ms, spread %.1f ms | "
              "PC arrival: median %.1f ms, spread %.1f ms"
              % (fid, len(frames), statistics.median(hw), hw_spread,
                 statistics.median(pc), pc_spread))
        print("    converter-timer periods:", sorted(set(round(x) for x in hw)))
        if hw_spread > 2.0 + 1e-6:
            print("FAIL id 0x%02X: converter-timer periods vary more than 2 ms" % fid)
            ok = False

    # 'Z0' after close: a frame from the master's monitor-transmit has no stamp
    mon = serial.Serial(monitor_port, timeout=0.3)
    mon.write(b"l\r")
    time.sleep(0.1)
    mon.read(200)
    cmd("C")
    cmd("l")
    m.write(b"t0221AB\r")
    time.sleep(0.3)
    line = mon.read(200)
    mon.write(b"C\r")
    cmd("C")
    plain = b"t0221AB\r" in line
    print("after close, monitor line:", line, "(no timestamp)" if plain else "")
    ok = ok and plain

    # wrap: frames 60 s apart in converter time map to the PC clock
    tin2 = USBtin()
    tin2.hw_timestamps = True
    tin2._ts_ref = None
    from uccbviewer.can_message import CANMessage
    a = CANMessage.from_string("t00C10AEA50")       # 59984 ms
    b = CANMessage.from_string("t00C10B000E")       # 14 ms, 30 ms later
    ta = tin2._rx_millis(a, 1000000.0)
    tb = tin2._rx_millis(b, 1000041.0)
    wrap_ok = round(tb - ta) == 30 and HW_TS_WRAP_MS == 60000
    print("wrap across 60 s: %.0f ms (expected 30)" % (tb - ta))
    ok = ok and wrap_ok

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
