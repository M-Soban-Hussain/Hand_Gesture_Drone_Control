from pymavlink import mavutil
import time

master = mavutil.mavlink_connection('COM10', baud=115200)

master.wait_heartbeat()
print("Connected")

# allow a moment
time.sleep(2)

# ARM command (more reliable way)
master.mav.command_long_send(
    master.target_system,
    master.target_component,
    mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
    0,
    1, 0, 0, 0, 0, 0, 0
)

print("ARM command sent")

# confirm state
msg = master.recv_match(type='HEARTBEAT', blocking=True, timeout=5)
print("Heartbeat received again")