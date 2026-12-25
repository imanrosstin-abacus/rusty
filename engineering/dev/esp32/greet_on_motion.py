"""Says a greeting on the Mac when the SR501 sees movement. Stops after 1 hour, or on Ctrl+C.

Run it from the project folder, with the ESP32 plugged in:
engineering/dev/esp32/.venv/bin/python engineering/dev/esp32/greet_on_motion.py
"""
import datetime, json, os, signal, subprocess, sys, time
import serial

PORT = "/dev/cu.usbserial-0001"
QUIET = 10      # seconds between two sentences
RUN = 3600


def log(text):
    line = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + text
    print(line, flush=True)


def open_port():
    s = serial.Serial(PORT, 115200, timeout=0.5, exclusive=True)
    s.rts = False   # RTS before DTR, so that the board does not reset
    s.dtr = False
    time.sleep(0.5)
    s.reset_input_buffer()   # old text that the Mac still holds
    s.readline()             # probably half a line
    return s


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    end = time.monotonic() + RUN
    port = previous = child = None
    spoke = -QUIET
    seen = waiting = False
    log("started, pid %d" % os.getpid())
    try:
        while time.monotonic() < end:
            if child and child.poll() is not None:
                if child.returncode:
                    log("ERROR: say failed with exit code %d" % child.returncode)
                child = None
            try:
                if port is None:
                    port = open_port()
                    previous, seen, waiting = None, False, False
                    log("port open")
                line = port.readline()
            except (serial.SerialException, OSError) as e:
                if port is None and not waiting:
                    log("ERROR: cannot open the port, trying again: %s" % e)
                elif port is not None:
                    log("ERROR: port lost, waiting for it: %s" % e)
                    port.close()
                    port = None
                waiting = True
                time.sleep(1)
                continue
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if not isinstance(m, dict) or m.get("sensor") != "motion":
                continue
            value = m.get("value")
            if not seen:
                seen = True
                log("first motion reading: %s" % value)
            if value == 1 and previous == 0:
                if time.monotonic() - spoke >= QUIET:
                    spoke = time.monotonic()
                    child = subprocess.Popen(["/usr/bin/say", "Hey, how's it going?"])
                    log("motion, spoke")
                else:
                    log("motion, silent (less than %d s since the last time)" % QUIET)
            previous = value
        log("stopped: 1 hour is over")
    except (KeyboardInterrupt, SystemExit):
        log("stopped on request")
    finally:
        if port:
            port.close()


main()
