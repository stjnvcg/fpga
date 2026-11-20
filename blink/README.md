# blink

Prvi FPGA projekat: LED koji trepće, napisan u SystemVerilogu i testiran iz Pythona (cocotb).
Sve radi u simulaciji, ploča ti još ne treba.

## Šta je gde

| Fajl | Šta je |
| --- | --- |
| `rtl/blink.sv` | Dizajn (hardver): brojač koji na svakih N taktova okrene LED |
| `tb/test_blink.py` | Testovi u Pythonu: tri scenarija koja proveravaju dizajn |
| `run_tests.py` | Kompajlira dizajn Icarusom i pušta testove |
| `sim_build/` | Izlaz simulacije (pravi se sam, sme da se obriše) |

## Pokretanje

Iz foldera `fpga` (jedan nivo iznad), u PowerShell-u:

```powershell
.\.venv\Scripts\python.exe blink\run_tests.py
```

Na kraju treba da piše `TESTS=3 PASS=3 FAIL=0`.

Talasni oblici (signali kroz vreme) se gledaju ovako:

```powershell
gtkwave blink\sim_build\blink.fst
```

U GTKWave-u levo klikni na `blink`, pa prevuci `clk`, `rst`, `led` i `cnt` u prozor sa signalima.
Navikni se da ovo otvaraš: gledanje talasnih oblika je u hardveru ono što je debager u softveru.

Python okruženje je zajedničko za sve projekte i opisano je u `README.md` u folderu `fpga`.

## Vežbe, ovim redom

1. **Pokvari dizajn namerno.** U `rtl/blink.sv` promeni `HALF_PERIOD - 1` u `HALF_PERIOD` i pusti testove.
   Pogledaj koji testovi padnu i šta piše u poruci, pa nađi tu grešku u GTKWave-u. Vrati kako je bilo.
2. **Dodaj ulaz `enable`.** Kad je 0, brojač stoji i LED ne menja stanje. Prvo napiši test koji pada, pa tek onda menjaj dizajn.
3. **Napravi PWM.** Novi modul sa parametrom za popunjenost (duty cycle), tako da LED „svetli" na 25%. Napiši test koji meri koliko taktova je izlaz na 1.
4. **Sledeći projekat: UART predajnik.** Tu prvi put pišeš mašinu stanja (FSM), a test u Pythonu može da dekoduje bajtove sa linije.

## Šta ovde namerno nema

- **Ploča i sinteza.** Kad kupiš ploču, ovaj isti `blink.sv` ide na nju. Treba samo da se doda fajl sa rasporedom pinova i da se `CLK_HZ` postavi na takt te ploče.
- **Verilator i `make`.** Na Windowsu su naporni. Kad ti zatrebaju (brža simulacija, veći projekti), prelazi se na WSL.
