# Automated ECU CAN Communication Testing Framework

A small portfolio project demonstrating Python-based automated validation of periodic ECU CAN messages using `python-can` and `pytest`. It runs entirely on a virtual CAN bus, so no Vector hardware or physical CAN interface is required.

> **Scope:** This is an educational simulation. It is not a production ECU test bench and does not claim Automotive SPICE SWE.6/SYS.5 process compliance.

## Features

- ECU simulator periodically transmits a Classical CAN status frame (standard ID `0x100`).
- Automated checks for message reception, DLC, cycle time, timeout behavior, and unexpected IDs.
- PyTest test execution and optional self-contained HTML report.
- No physical CAN adapter required.

## Requirements

- Python 3.10 or newer
- pip

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run the commands below instead:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -v
```

## Run the tests

```powershell
python -m pytest -v
```

Generate an HTML report:

```powershell
python -m pytest -v --html=report.html --self-contained-html
```

Open `report.html` in your browser.

## Test cases

| Test ID | Description | Expected result |
|---|---|---|
| TC_001 | Receive ECU status message | CAN ID `0x100` is received |
| TC_002 | Validate payload length | DLC is 8 bytes |
| TC_003 | Validate cycle time | 100 ms ± 10 ms |
| TC_004 | Detect missing message | No frame is received when simulator is stopped |
| TC_005 | Reject unexpected CAN ID | Frame with ID `0x555` is not accepted as status |

## Project structure

```text
ecu-can-automation/
├── src/
│   ├── __init__.py
│   ├── can_test_client.py
│   └── ecu_simulator.py
├── tests/
│   ├── conftest.py
│   └── test_ecu_can.py
├── .gitignore
├── pytest.ini
├── README.md
└── requirements.txt
```

## How it works

Two independent `python-can` virtual bus endpoints share a unique channel name: one endpoint belongs to the ECU simulator and the other to the test receiver. The simulator sends frames in a background thread. PyTest receives frames and validates the expected behavior.

## Next improvements

- Add DBC-based signal encoding/decoding with `cantools`.
- Add diagnostic testing (UDS) with `udsoncan`.
- Integrate with Vector CANoe using its supported automation interfaces.
- Add GitHub Actions CI to run tests on each push.
- Add configurable fault injection (wrong DLC, delayed frames, missing frames).

## Author

Created as an automotive software testing and Python automation learning project.
