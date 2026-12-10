Digital Input/Output Module (DIO) Functionality
================================================

The DIO module can be configured in two modes: **wet contact** and **dry contact**. 
The outputs function as open drains. The inputs are high impedance. 

1. **DO Output Configurations:**

   **DO Wet Contact Mode (Suitable for Inductive Load Operation)**

   To function properly, the **V+ pin of the module should be connected to external power and ground**. The **high side of the load**
   should be connected to the **external power source**, and the **low side to the module DO pin**.

   * **Load current should not exceed 150 mA.**
   * **Reference Voltage ranges should be 5 V to 30 V.**
   * Floating voltage, also when pulled high by an external source load, is recognized as **logic 1**.
   * Ground, low-impedance path to isolated ground, is recognized as **logic 0**.

   **Setup required for Output:**

   * Vin + GND + Pull up (10 kOhm acceptable) + Pin Connections

   **DO Dry Contact Mode**

   * Voltage is provided by the system. Each DO will output **11 V - 12.6 V when active**.
   * High signal (11-12.6 VDC) is recognized as **logic 1**.
   * Ground, specifically low-impedance path to isolated ground, is recognized as **logic 0**.

   **Setup required for Output:**

   * Shared GND + Pin Connections

2. **Digital Input (DI) Configurations**

   **DI Wet Contact Mode**

   There is **no internal pull-up** to the DI[0:7] pins when set to WET mode.

   * Externally supplied 0 V - 3 V is recognized as **logic 1**.
   * Externally supplied 5 V - 30 V is recognized as **logic 0**.

   **Setup required for Input:**

   * Vin + GND + Pull up (10 kOhm acceptable) + Pin Connections

   **DI Dry Contact Mode**

   When the contact type is set to DRY mode, DI[0:7] are **pulled up to the internal isolated ~12V supply**.

   * An open/floating connection is recognized as **logic 1**.
   * A short to GND is recognized as **logic 0**.

   **Setup required for Input:**

   * Shared GND + Pin Connections

Operations are blocking but can be threaded to accomodate other processing operations, 
though the DIO card can only retrieve one value at a time over UART.

**Pinout**

.. code-block:: text

    ---------------------------------------------------------------
    ||  _     _     _     _     _     _     _     _     _     _  ||
    || |_|   |_|   |_|   |_|   |_|   |_|   |_|   |_|   |_|   |_| || Digital Input
    || INT | DI7 | DI6 | DI5 | DI4 | DI3 | DI2 | DI1 | DI0 |  -  ||
    ---------------------------------------------------------------
    ||  _     _     _     _     _     _     _     _     _     _  ||
    || |_|   |_|   |_|   |_|   |_|   |_|   |_|   |_|   |_|   |_| || Digital Output
    || GND | DO7 | DO6 | DO5 | DO4 | DO3 | DO2 | DO1 | DO0 |  +  ||
    ---------------------------------------------------------------

**Command Summary**


**NOTE**: for more information on pin values and their relationship to contact states, please refer to the MCU documentation 
spec sheet.

+-------------------------+-------------------------------+----------------------------------------+----------------------+
| Command                 | Description                   | Parameters                             | Returns              |
+=========================+===============================+========================================+======================+
| `get_di`                | Read digital input pin state  | pin val (0-7)                          | (0, 1)               |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `get_do`                | Read digital output pin state | pin val (0-7)                          | (0, 1)               |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `set_do`                | Set digital output pin state  | pin val (0-7) \| state (0:low, 1:high) | status               |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `set_all_do`            | Set all DO pin states         | list of desired pin states             | status list          |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `get_all_do`            | Read all DO pin states        |                                        | list of pin states   |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `get_all_input_states`  | Read all DI pin states        |                                        | list of pin states   |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `get_all_output_states` | Read all DO pin states        |                                        | list of pin states   |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `get_all_io_states`     | Read all DIO pin states       |                                        | list of pin states   |
+-------------------------+-------------------------------+----------------------------------------+----------------------+
| `set_all_output_states` | Set all DIO pin states        |   list of 8 pin states                 | list of pin statuses |
+-------------------------+-------------------------------+----------------------------------------+----------------------+

**Parameter Summary For Contact Modes**

+------------------+---------------------------------+---------------+---------------+
| Command          | Description                     | Parameters    | Returns       |
+==================+=================================+===============+===============+
| `set_di_contact` | Set digital input contact type  | (0:wet, 1:dry)|               |
+------------------+---------------------------------+---------------+---------------+
| `set_do_contact` | Set digital output contact type | (0:wet, 1:dry)|               |
+------------------+---------------------------------+---------------+---------------+
| `get_di_contact` | Read digital input contact type |               | (0:wet, 1:dry)|
+------------------+---------------------------------+---------------+---------------+
| `get_do_contact` | Read digital output contact type|               | (0:wet, 1:dry)|
+------------------+---------------------------------+---------------+---------------+

**Remote Power Button (K42x CAN/DIO card only)**

One DI pin can act as the host power button. While the pin reads the bound logic state, the card
asserts the power button signal (short press = power button event, about 4 s or longer = hard power off).
The binding is saved on the card. The state uses the same logic values as ``get_di``.

+------------------+------------------------------------------+---------------------------+-------------------------------+
| Command          | Description                              | Parameters                | Returns                       |
+==================+==========================================+===========================+===============================+
| `set_di_pwr`     | Bind a DI pin as the remote power button | pin (0-7) \| state (0, 1) | status                        |
+------------------+------------------------------------------+---------------------------+-------------------------------+
| `get_di_pwr`     | Read the current binding                 |                           | (pin, state) or None          |
+------------------+------------------------------------------+---------------------------+-------------------------------+
| `reset_di_pwr`   | Disable the remote power button          |                           | status                        |
+------------------+------------------------------------------+---------------------------+-------------------------------+