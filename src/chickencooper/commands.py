import requests
import time
import chickencooper.globals as globals
import chickencooper.config as config


IP = config.IP # ESP 32 IP

def send_command(cmd, try_number_passed=0):
    try_number = try_number_passed or 0 
    try:
        response = requests.get(f"{IP}/command", params={"cmd": cmd}, timeout=3)
        print(f"Sent '{cmd}' -> Reply: {response.text}")
    except requests.exceptions.RequestException as error:
        try_number = try_number + 1
        if try_number <= 3:
            print(f"Retry #" + str(try_number))
            time.sleep(1)
            return send_command(cmd, try_number)
        elif try_number > 3:
            print(f"Connection failed: {error}")
            return None