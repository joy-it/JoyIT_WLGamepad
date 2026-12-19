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
        if state['valid']:
            print(  f"| Buttons: {state['buttons']} \t | \tSticks: LX: {state['sticks']['LX']}\t" 
            f"LY:{state['sticks']['LY']} RX: {state['sticks']['RX']} RY:{state['sticks']['RY']}\t|")
        time.sleep(0.1)
except KeyboardInterrupt:
    # release the pins of the controller
    controller.close()