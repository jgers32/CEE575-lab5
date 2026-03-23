import serial
import time
from glob import glob

# Use the Photon/P1 serial device detected on Linux.
# Important: do not run "particle serial monitor --follow" at the same time,
# because only one process can read the serial port at once.
serial_port = "/dev/ttyACM0"
baud_rate = 9600


def detect_serial_port(default_port):
	# Prefer explicit default if present, otherwise pick the first ttyACM device.
	if default_port in glob("/dev/ttyACM*"):
		return default_port

	acm_ports = sorted(glob("/dev/ttyACM*"))
	if acm_ports:
		return acm_ports[0]

	return default_port

def open_serial_with_retry(port, baud):
	while True:
		try:
			return serial.Serial(port, baud, timeout=1)
		except serial.SerialException as exc:
			print(f"Serial open failed ({exc}). Retrying in 1s...")
			time.sleep(1)


serial_port = detect_serial_port(serial_port)
ser = open_serial_with_retry(serial_port, baud_rate)

print(f"Listening on {serial_port} at {baud_rate} baud. Press Ctrl+C to stop.")

try:
	while True:
		try:
			reading = ser.readline().decode("utf-8", errors="replace").strip()
			if reading:
				print(reading)
		except serial.SerialException as exc:
			print(f"\nSerial connection lost ({exc}). Reconnecting...")
			try:
				ser.close()
			except Exception:
				pass
			time.sleep(1)
			ser = open_serial_with_retry(serial_port, baud_rate)
except KeyboardInterrupt:
	print("\nStopped serial read.")
finally:
	if ser.is_open:
		ser.close()
