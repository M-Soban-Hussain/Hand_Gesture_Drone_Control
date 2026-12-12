# Hand Gesture Drone Control

An internship project that uses a webcam and a TensorFlow Lite image classifier to recognize hand gestures and send arming and RC-channel override commands to a Pixhawk-compatible flight controller over MAVLink.

> **Safety:** This is an experimental prototype, not a flight-certified control system. The current script can arm a vehicle and change its throttle. Remove all propellers before setup and testing. Do not use it for flight until the autopilot, communication link, gesture mapping, and failsafe behavior have been independently reviewed and tested.

## Project overview

The application captures webcam frames, mirrors them, resizes them to 224 × 224 pixels, converts BGR to RGB, normalizes the pixel values, and runs inference using a TensorFlow Lite model. It classifies three labels: **Fist**, **Open Hand**, and **Point**.

The drone-control script, final.py, connects to a MAVLink endpoint configured in the source as COM10 at 115200 baud. It waits for an autopilot heartbeat and sends commands when a new gesture is recognized with confidence greater than 85%.

| Recognized gesture | Action in final.py |
| --- | --- |
| Open Hand | Sends an arm command, waits two seconds, then overrides throttle channel 3 to 1100 |
| Point | Overrides throttle channel 3 to 1100 |
| Fist | Overrides throttle channel 3 to 1000, then sends a disarm command |

The action is triggered only when the recognized label changes and confidence is above the threshold. The code does not continuously send the override while a gesture is held.

## Project files

| File or folder | Purpose |
| --- | --- |
| final.py | Webcam inference plus MAVLink arming, disarming, and throttle override |
| run.py | Webcam gesture recognition and on-screen label/confidence display; no drone commands |
| print.py | Webcam gesture recognition that also prints each prediction to the terminal; no drone commands |
| test.py | Serial/MAVLink connectivity and arm-command test; it can arm the autopilot |
| model.tflite | TensorFlow Lite model used by the scripts |
| labels.txt | Class labels: Fist, Open Hand, Point |
| converted_tflite/ | Converted model and labels |
| converted_tflite.zip | Archive of the converted model and labels |

The model files in model.tflite and converted_tflite/model_unquant.tflite are identical copies. The repository includes these existing files; it does not include the original training dataset or training code.

## Hardware and software requirements

### For gesture recognition only

- Windows 10 or 11, 64-bit
- Python 3.11, 64-bit
- A working webcam
- Git for Windows
- Microsoft Visual C++ Redistributable for Visual Studio 2015–2022
- Python packages installed in the steps below

### For drone communication

In addition to the above:

- A Pixhawk-compatible autopilot connected to the computer by a USB data cable or MAVLink telemetry link
- A Windows serial/COM port for that connection
- Autopilot firmware and configuration that support the MAVLink arm/disarm command and RC channel overrides used by this script

The code confirms a Pixhawk-style MAVLink connection, but it does **not** identify the autopilot firmware or drone airframe. It does not establish whether the original setup used ArduPilot or PX4. Check the actual controller and firmware before use. The commands and RC override behavior may need firmware-specific configuration or code changes, especially for PX4. Use the ground-control software appropriate to the installed firmware to inspect the vehicle and configure its safety settings.

## Clone the repository

Install Git for Windows first. You can clone the project into any folder where you keep development work. For example, in PowerShell:

~~~powershell
New-Item -ItemType Directory -Force "$HOME\source" | Out-Null
Set-Location "$HOME\source"
git clone https://github.com/M-Soban-Hussain/Hand_Gesture_Drone_Control.git
Set-Location .\Hand_Gesture_Drone_Control
~~~

Keep the terminal in the repository directory for the setup and run commands below. The Python scripts refer to the model and label files by relative path.

## Create the Python environment

Install 64-bit Python 3.11 and ensure the Python launcher (py) is available. Then, from the cloned repository directory, run:

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install tensorflow==2.15.1 opencv-python pymavlink pyserial
~~~

TensorFlow 2.15.1 is specified here for a consistent native-Windows CPU setup. TensorFlow's newer releases have different Windows and GPU support; check the official installation page before changing the version. This project does not require a CUDA-capable GPU.

If PowerShell blocks activation of the virtual environment, open a new PowerShell session or use the environment's Python executable directly:

~~~powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install tensorflow==2.15.1 opencv-python pymavlink pyserial
~~~

The scripts import packages from that same Python environment. Do not install dependencies into one Python and launch the scripts with another.

## Run gesture recognition without connecting a drone

Start with webcam-only inference. These scripts do not send MAVLink commands:

~~~powershell
python run.py
~~~

Or, to also print predictions in the terminal:

~~~powershell
python print.py
~~~

A camera window should display the predicted label. Press **Q** while the window is focused to quit. Run these commands from the repository directory so the script can locate model.tflite and labels.txt.

## Configure and run the MAVLink version

Do not proceed to motor testing until the camera-only version works and the flight controller is safely secured with **all propellers removed**.

1. Identify the autopilot model, firmware (ArduPilot or PX4), and its configured MAVLink connection.
2. Connect the controller using a data-capable USB cable or an appropriate telemetry link. Install the board's USB-to-serial driver if Windows requires one.
3. In Windows **Device Manager → Ports (COM & LPT)**, identify the port assigned to the autopilot. Close any ground-control application that is using that port; serial ports are commonly exclusive.
4. The source currently uses COM10 and 115200 baud. If your connection uses a different port or baud rate, the source connection string must be updated to match it before running. No command-line options or configuration file are provided.
5. Confirm the autopilot is configured to accept the relevant MAVLink command and RC channel overrides. Do not assume defaults are safe or compatible.
6. With propellers removed, run:

~~~powershell
python final.py
~~~

The script waits for an autopilot heartbeat before opening the camera loop. If it cannot connect, verify the COM port, baud rate, cable/telemetry wiring, autopilot MAVLink configuration, and that no other application has the port open.

test.py sends an arm command after receiving a heartbeat. It is not required for normal gesture recognition and must only be used with the vehicle secured and propellers removed.

## Limitations and safety considerations

- The serial device and baud rate are hard-coded in final.py and test.py.
- There is no explicit cleanup path that guarantees throttle reset or disarm when the camera fails, the program exits, or an exception occurs. Pressing Q is not an emergency stop.
- MAVLink RC overrides and their timeout/acceptance behavior depend on autopilot firmware and configuration.
- Gesture recognition can be affected by lighting, background, camera position, hand orientation, and gestures that resemble the training classes.
- The scripts use a confidence threshold but do not include gesture dwell time, multi-frame confirmation, an explicit emergency-stop gesture, or a tested communication-loss failsafe.
- The repository contains inference scripts and converted model artifacts; it does not contain training code or the original dataset.

Test the camera, serial connection, commands, failsafe response, and autopilot behavior separately in a controlled environment. Keep a conventional RC transmitter and a tested means of disarming the vehicle available. Never test with propellers installed until the entire system has been independently validated.

## References

- [TensorFlow pip installation guide](https://www.tensorflow.org/install/pip)
- [PyMAVLink project and installation notes](https://github.com/ArduPilot/pymavlink)
- [ArduPilot MAVLink command reference](https://ardupilot.org/dev/docs/mavlink-commands.html)
