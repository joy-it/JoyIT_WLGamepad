from wlgamepad import WLGamepad
import time

# initilize controller
controller = WLGamepad()

# setup communication with controller and enable analog mode
if not controller.setup_controller():
    print("Analog mode not confirmed, press the ANALOG/MODE button of the gamepad.")

try:
    while True:
        # read pressed keys and coordinates from stick
        state = controller.read_controller()
        # print values
        print(  f"ID: {state['id']:02X} valid: {state['valid']} | "
                f"Buttons: {state['buttons']} | \t\t")
        time.sleep(0.1)
except KeyboardInterrupt:
    # release the pins of the controller
    controller.close()