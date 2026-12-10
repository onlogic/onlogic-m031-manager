"""
Author: OnLogic - firmwareengineeringteam@onlogic.com
For:    K42x
Title:  K42x CAN/DIO card remote power button demonstration

Description:
    Binds a digital input as the remote power button for the host, reads the
    binding back, and optionally clears it.

    While the bound DI pin reads the chosen logic state, the CAN/DIO card asserts
    the host power button signal for the same duration:
        - short press: standard power button event (per the OS power button setting)
        - about 4 seconds or longer: hard power off
    The binding is saved on the card and kept after a power cycle.

    Logic state meaning (same as get_di):
        Wet contact (default): logic 0 = 5-30 V applied, logic 1 = 0-3 V
        Dry contact:           logic 0 = shorted to GND,  logic 1 = open

Usage:
    Windows: python dio_remote_power_button.py [--pin 0] [--state 0] [--reset]

    Linux in venv:
        sudo <path/to/venv>/bin/python3 dio_remote_power_button.py --pin 0 --state 0

NOTE:
    - Supported on K42x CAN/DIO expansion cards only (not on K/HX-52x DIO cards).
    - Wiring example (wet contact mode): external 5-30 VDC supply, positive terminal through a
      momentary switch to the selected DI pin, supply ground to the DIO "-" (ISO_GND) pin.
"""

import argparse
from OnLogicM031Manager import DioHandler
from OnLogicM031Manager.command_set import StatusTypes


def main():
    '''main, implementation of session logic.'''
    parser = argparse.ArgumentParser(description="K42x DIO remote power button demo")
    parser.add_argument("--pin", type=int, default=0, help="DI pin to bind (0-7), default 0")
    parser.add_argument("--state", type=int, default=0,
                        help="DI logic state that presses the button (0 or 1), default 0")
    parser.add_argument("--reset", action="store_true", help="clear the binding instead of setting it")
    args = parser.parse_args()

    # Set to None outside exception handling in case of improper class initialization
    my_dio = None

    try:
        # Serial port defaults to the CDC descriptor of the DIO card if present
        my_dio = DioHandler()
        my_dio.claim()

        print("Current binding:", my_dio.get_di_pwr())

        if args.reset:
            status = my_dio.reset_di_pwr()
        else:
            status = my_dio.set_di_pwr(args.pin, args.state)

        # status is 0 on success, negative StatusTypes value on failure
        if status != StatusTypes.SUCCESS:
            print("Command failed:", my_dio.status_decoder(status))
            return

        binding = my_dio.get_di_pwr()
        if binding is None:
            print("Remote power button: disabled")
        else:
            pin, state = binding
            print(f"Remote power button: DI{pin}, active at logic {state}")

    finally:
        print("Exiting...")
        if my_dio is not None:
            my_dio.release()


if __name__ == "__main__":
    main()
