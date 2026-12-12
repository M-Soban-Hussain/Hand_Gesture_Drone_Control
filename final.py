import cv2
import numpy as np
import tensorflow as tf
from pymavlink import mavutil
import time

# ---------------- PIXHAWK CONNECT ----------------
master = mavutil.mavlink_connection('COM10', baud=115200)
master.wait_heartbeat()
print("Connected to Pixhawk")

time.sleep(2)

# ---------------- ARM FUNCTION ----------------
def arm_drone():
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        1, 0, 0, 0, 0, 0, 0
    )
    print("ARMED")

# ---------------- DISARM ----------------
def disarm_drone():
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        0, 0, 0, 0, 0, 0, 0
    )
    print("DISARMED")

# ---------------- THROTTLE ----------------
def set_throttle(rc3):
    master.mav.rc_channels_override_send(
        master.target_system,
        master.target_component,
        1500, 1500, rc3, 1500, 1500, 1500, 1500, 1500
    )

# ---------------- MODEL ----------------
interpreter = tf.lite.Interpreter(model_path="model.tflite")
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

labels = ["Fist", "Open Hand", "Point"]

# ---------------- CAMERA ----------------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

last_label = ""

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)

    # preprocess
    img = cv2.resize(frame, (224, 224))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32) / 255.0
    img = np.expand_dims(img, axis=0)

    # inference
    interpreter.set_tensor(input_details[0]['index'], img)
    interpreter.invoke()

    output = interpreter.get_tensor(output_details[0]['index'])
    output = np.squeeze(output)

    class_id = np.argmax(output)
    confidence = output[class_id] * 100

    label = labels[class_id]

    # display
    cv2.putText(frame, f"{label} {confidence:.1f}%",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0), 2)

    cv2.imshow("Drone Control", frame)

    # ---------------- STABLE LOGIC ----------------
    if label != last_label and confidence > 85:

        if label == "Open Hand":
            print("OPEN HAND → ARM + THROTTLE")
            arm_drone()
            time.sleep(2)
            set_throttle(1100)

        elif label == "Point":
            print("POINT → LOW THROTTLE")
            set_throttle(1100)

        elif label == "Fist":
            print("FIST → IDLE")
            set_throttle(1000)
            disarm_drone()

        last_label = label

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()