import requests
import time
import chickencooper.config as config


IP = config.IP  # ESP 32 IP

EXPECTED_RESPONSES = {
    "CLOSE_DOOR": ("CLOSED", True),
    "OPEN_DOOR": ("OPEN", False),
}


def _build_base_url(ip):
    """Normalize an IP or URL string into a base HTTP URL without a trailing slash."""
    base = ip.strip().rstrip("/")
    if not base.startswith(("http://", "https://")):
        base = f"http://{base}"
    return base


def _is_command_successful(cmd, payload):
    """Verify the ESP32 JSON payload confirms the requested command and expected door state."""
    if not isinstance(payload, dict):
        return False
    if payload.get("ok") is not True or payload.get("command") != cmd:
        return False
    if cmd in EXPECTED_RESPONSES:
        expected_status, expected_door_closed = EXPECTED_RESPONSES[cmd]
        if payload.get("status") != expected_status or payload.get("door_closed") is not expected_door_closed:
            return False
    return True


def send_command(cmd, try_number_passed=0):
    """Send a door command to the ESP32 and return True only when confirmed successful."""
    try_number = try_number_passed or 0
    base_url = _build_base_url(IP)
    try:
        response = requests.get(f"{base_url}/command", params={"cmd": cmd}, timeout=3)
    except requests.exceptions.RequestException as error:
        try_number = try_number + 1
        if try_number <= 3:
            print("Retry #" + str(try_number))
            time.sleep(1)
            return send_command(cmd, try_number)
        print(f"Connection failed: {error}")
        return False

    print(f"Sent '{cmd}' -> HTTP {response.status_code} | Reply: {response.text}")

    if response.status_code != 200:
        return False

    try:
        payload = response.json()
    except ValueError:
        print(f"Invalid JSON response for '{cmd}': {response.text}")
        return False

    if not _is_command_successful(cmd, payload):
        print(f"Command '{cmd}' was not confirmed by ESP32: {payload}")
        return False

    return True
