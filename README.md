# JoyIT_WLGamepad
Library to use the SBC-WLGamepad with the Raspberry Pi

## Installation
You can install this library from PyPI.
To install it for the current user on your Raspberry Pi, use the following command:

```
pip install JoyIT-WLGamepad
```

## Example
You need to clone this repository on your Raspberry Pi to be able to execute the example code.

```
git clone https://github.com/joy-it/JoyIT_WLGamepad
```

Afterward, you need to move into the directory and activate the virtual environment with the following commands.

```
cd JoyIT_WLGamepad
python -m venv --system-site-packages env
source env/bin/activate
```

Then you can execute the example with the following command.

```
python3 examples/example.py
```

## Usage
```python
from wlgamepad import WLGamepad

controller = WLGamepad()                 # default pins ATT=17, CLK=18, CMD=27, DATA=22
if not controller.setup_controller():    # enables analog mode, returns True if confirmed
    print("Analog mode not confirmed")
state = controller.read_controller()
if state["valid"]:
    print(state["id"], state["buttons"], state["sticks"])
controller.close()                       # release the pins
```

| Method / attribute | Description |
| --- | --- |
| `WLGamepad(ATT=17, CLK=18, CMD=27, DATA=22, *, clock_delay_us=4, byte_delay_us=16, att_delay_us=20, retries=2)` | Set up the pins. The timing parameters set the pauses of the bit-banged PS2 protocol. |
| `setup_controller(attempts=5)` | Enable analog mode. Returns `True` if the controller confirmed it (ID `0x73`/`0x79`). |
| `read_controller()` | Returns `id`, `valid`, `buttons`, `sticks` and `raw`. Disturbed answers are read again up to `retries` times; `valid` is `False` if all reads failed. |
| `close()` | Release the pins. Can also be used as a context manager (`with WLGamepad() as controller:`). |
| `bad_reads` | Number of discarded answers since start. |

## Performance
The protocol is bit-banged with `RPi.GPIO`, so the speed of the GPIO module determines the read time. On a Raspberry Pi 3 the original `RPi.GPIO` needs only a few microseconds per call, the compatibility layer `rpi-lgpio` takes considerably longer (about 8 ms instead of about 1-2 ms per reading). On a Raspberry Pi 1-4 install the original package with `pip install RPi.GPIO` if possible; `rpi-lgpio` is only required on the Raspberry Pi 5.

Wireless receivers may fall back to digital mode (ID `0x41`) after a reconnection. Call `setup_controller()` again in that case.

## AI assistance disclosure
AI tools were used to assist with parts of the code, code review, and documentation AI-assisted tools were used in parts of this library's development, including code implementation, code review, example sketches, and documentation. All AI-assisted content has been reviewed, verified, and tested on target hardware by our engineering team prior to release. This software is provided under the terms and warranty disclaimers of the repository's license. 