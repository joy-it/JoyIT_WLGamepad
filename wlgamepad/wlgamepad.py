import RPi.GPIO as GPIO
import time

def _busy_wait_us(us):
    """
    wait actively for a few microseconds (time.sleep() is far too coarse for this)
    """
    end = time.perf_counter() + us * 1e-6
    while time.perf_counter() < end:
        pass

class WLGamepad:

    # controller IDs: 0x41 digital mode, 0x73 / 0x79 analog modes
    VALID_IDS = (0x41, 0x73, 0x79)
    ANALOG_IDS = (0x73, 0x79)

    # complete 9 byte configuration commands
    _POLL = (0x01, 0x42, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)
    _ENTER_CONFIG = (0x01, 0x43, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00)
    # analog mode, mode button locked
    _SET_ANALOG = (0x01, 0x44, 0x00, 0x01, 0x03, 0x00, 0x00, 0x00, 0x00)
    _EXIT_CONFIG = (0x01, 0x43, 0x00, 0x00, 0x5A, 0x5A, 0x5A, 0x5A, 0x5A)


    # define name of buttons
    BUTTONS = [
        "Select", "L3", "R3", "Start",
        "Up", "Right", "Down", "Left",
        "L2", "R2", "L1", "R1",
        "Triangle", "Circle", "Cross", "Square"
    ]

    def __init__(self, ATT = 17, CLK = 18 , CMD = 27 , DATA = 22, *, clock_delay_us = 4, byte_delay_us = 16, att_delay_us = 20, retries = 2):
        """
        method to initilize controller with default pins
       
        :param int clock_delay_us: wait time per clock half period in microseconds
        :param int byte_delay_us: pause between two bytes in microseconds
        :param int att_delay_us: pause after pulling ATT low in microseconds
        :param int retries: repeated reads if an answer is invalid
        """
        # set pins with the communication
        self.ATT = ATT
        self.CLK = CLK
        self.CMD = CMD
        self.DATA = DATA

        # timing of the communication
        self.clock_delay_us = clock_delay_us
        self.byte_delay_us = byte_delay_us
        self.att_delay_us = att_delay_us
        self.retries = retries

        # number of discarded readings (statistics)
        self.bad_reads = 0

        # initilize pins; pins of a previous run that was not cleaned up are reused without warning
        GPIO.setwarnings(False)
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.ATT, GPIO.OUT, initial=1)
        GPIO.setup(self.CLK, GPIO.OUT, initial=1)
        GPIO.setup(self.CMD, GPIO.OUT, initial=1)
        GPIO.setup(self.DATA, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    def _transfer(self,data):
        """
        method to transfer data to controller
        """
        value = 0
        for i in range(8):
            GPIO.output(self.CMD, (data >> i) & 1)
            GPIO.output(self.CLK, 0)
            if self.clock_delay_us:
                _busy_wait_us(self.clock_delay_us)
            if GPIO.input(self.DATA):
                value |= (1 << i)
            GPIO.output(self.CLK, 1)
            if self.clock_delay_us:
                _busy_wait_us(self.clock_delay_us)
        if self.byte_delay_us:
            _busy_wait_us(self.byte_delay_us)
        return value
    
    def _command(self, data):
        """
        method to send one complete command and return the answer
        """
        GPIO.output(self.ATT, 0)
        if self.att_delay_us:
            _busy_wait_us(self.att_delay_us)
        answer = [self._transfer(b) for b in data]
        GPIO.output(self.ATT, 1)
        return answer

    def _is_valid(self, raw):
        """
        method to check an answer: known controller ID and 0x5A as third byte
        """
        return raw[1] in self.VALID_IDS and raw[2] == 0x5A

    def read_controller(self):
        """
        method which returns all controller values
        """
        raw = self._command(self._POLL)
        for _ in range(self.retries):
            if self._is_valid(raw):
                break
            self.bad_reads += 1
            _busy_wait_us(50)
            raw = self._command(self._POLL)
        valid = self._is_valid(raw)
        if not valid:
            self.bad_reads += 1

        # setup reading of controller
        btn_low, btn_high = raw[3], raw[4]
        axes = raw[5:9]

        # read which buttons are pressed
        buttons = []
        btn_word = (btn_high << 8) | btn_low
        for i in range(16):
            if not (btn_word & (1 << i)):
                buttons.append(self.BUTTONS[i])

        return {
            "id": raw[1], # Controller ID
            "valid": valid, # False if the answer was disturbed
            "buttons": buttons, # pressed buttons
            "sticks": {
                "LX": axes[2],
                "LY": axes[3],
                "RX": axes[0],
                "RY": axes[1] # analog values 0-255 of joystick axes
            },
            "raw": [f"{b:02X}" for b in raw] # raw values
        }

    def setup_controller(self, attempts = 5):
        """
        method to setup communication with controller and enable analog mode
        returns True if the analog mode was confirmed by the controller

        :param int attempts: number of attempts
        """
        for _ in range(attempts):
            self._command(self._POLL)
            time.sleep(0.002)
            # enter configuration mode
            self._command(self._ENTER_CONFIG)
            time.sleep(0.002)
            # set analog mode
            self._command(self._SET_ANALOG)
            time.sleep(0.002)
            # exit configuration mode
            self._command(self._EXIT_CONFIG)
            time.sleep(0.01)
            # check if the controller is in analog mode
            raw = self._command(self._POLL)
            if raw[1] in self.ANALOG_IDS and raw[2] == 0x5A:
                return True
            time.sleep(0.02)
        return False

    def close(self):
        """
        method to cleanup communication with controller
        """
        GPIO.cleanup([self.ATT, self.CLK, self.CMD, self.DATA])

    def __enter__(self):
        """
        method to use the controller in a with statement
        """
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """
        method to cleanup communication with controller when leaving a with statement
        """
        self.close()