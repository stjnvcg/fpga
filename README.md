# FPGA projekti

Projekti u SystemVerilogu, testirani iz Pythona pomoću [cocotb](https://www.cocotb.org/) i simulatora Icarus Verilog.
Svaki projekat je u svom folderu, sa dizajnom u `rtl/` i testovima u `tb/`.

| Projekat | Šta je | Šta se tu uči |
| --- | --- | --- |
| [blink](blink/) | LED koji trepće preko brojača | takt, reset, registri, prvi cocotb testovi |
| [uart_tx](uart_tx/) | UART predajnik 8N1 | mašina stanja (FSM), baud brojač, test koji dekoduje liniju |

Plan: UART prijemnik → VGA → SPI/I2C → AXI.

## Pokretanje testova

Iz ovog foldera:

```powershell
.\.venv\Scripts\python.exe blink\run_tests.py
.\.venv\Scripts\python.exe uart_tx\run_tests.py
```

## Okruženje

Potrebni su [Icarus Verilog](https://bleyer.org/icarus/) (sa GTKWave-om) i [uv](https://docs.astral.sh/uv/).
Jedno Python okruženje služi svim projektima:

```powershell
uv venv --python 3.13 --python-preference only-managed .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

Na Windowsu `.venv` mora da se napravi preko `uv` sa njegovim Pythonom, ne sa Pythonom iz Microsoft Store-a.
Simulator učitava `python313.dll`, a Store verzija stoji u zaštićenom folderu, pa simulacija pukne sa `Access is denied`.

## Novi projekat

Napravi folder pored `blink` sa istom strukturom (`rtl/`, `tb/`, `run_tests.py`) i dodaj red u tabelu iznad.
