from datetime import time

IP = "0.0.0.0" # The IP of the microcontroller
DOOR_THRESHOLD = 5 # The amount of chickens that need to be in the region to send the closing command
TIME_CUTOFF = time(18,0,0)
EMERGENCY_FALLBACK_TIME = time(21,0,0)
OPEN_TIME = time(7,0,0)