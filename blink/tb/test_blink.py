"""cocotb testovi za rtl/blink.sv.

Svaka funkcija sa @cocotb.test() je jedan test. `dut` (Device Under Test) je
tvoj modul: dut.clk, dut.rst i dut.led su njegovi signali.

`await` ovde ne ceka pravo vreme nego vreme SIMULACIJE - npr.
`await RisingEdge(dut.clk)` pusta simulator da radi do sledece rastuce ivice takta.
"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge

CLK_PERIOD_NS = 10  # 100 MHz u simulaciji; stvarna vrednost je nebitna za logiku


def half_period(dut) -> int:
    """Broj taktova izmedju dve promene LED-a, procitan iz parametara modula."""
    return int(dut.CLK_HZ.value) // (2 * int(dut.BLINK_HZ.value))


async def start_and_reset(dut, cycles: int = 3) -> None:
    """Pokreni takt, drzi reset nekoliko taktova, pa ga pusti."""
    cocotb.start_soon(Clock(dut.clk, CLK_PERIOD_NS, unit="ns").start())
    dut.rst.value = 1
    for _ in range(cycles):
        await RisingEdge(dut.clk)
    # Signale menjamo i citamo na OPADAJUCOJ ivici: registri se upisuju na rastucoj,
    # pa je na opadajucoj sve vec stabilno i nema trke izmedju testa i hardvera.
    await FallingEdge(dut.clk)
    dut.rst.value = 0


async def cycles_until_change(dut, limit: int) -> int:
    """Vrati broj taktova do sledece promene LED-a (padne ako se ne desi do `limit`)."""
    before = int(dut.led.value)
    for n in range(1, limit + 1):
        await FallingEdge(dut.clk)
        if int(dut.led.value) != before:
            return n
    raise AssertionError(f"LED se nije promenio za {limit} taktova")


@cocotb.test()
async def led_is_off_during_reset(dut):
    """Dok je reset aktivan, LED mora da bude ugasen i da tako ostane."""
    cocotb.start_soon(Clock(dut.clk, CLK_PERIOD_NS, unit="ns").start())
    dut.rst.value = 1
    for _ in range(3 * half_period(dut)):
        await FallingEdge(dut.clk)
        assert int(dut.led.value) == 0, "LED se upalio dok je reset aktivan"


@cocotb.test()
async def led_toggles_every_half_period(dut):
    """Posle reseta LED menja stanje tacno svakih HALF_PERIOD taktova."""
    half = half_period(dut)
    await start_and_reset(dut)

    expected_level = 1  # iz reseta izlazi ugasen, pa je prva promena paljenje
    for toggle in range(6):
        n = await cycles_until_change(dut, limit=2 * half)
        assert n == half, f"promena #{toggle}: {n} taktova umesto {half}"
        assert int(dut.led.value) == expected_level
        expected_level ^= 1


@cocotb.test()
async def reset_in_the_middle_restarts_counting(dut):
    """Reset usred rada gasi LED i brojanje krece ispocetka."""
    half = half_period(dut)
    await start_and_reset(dut)

    # Sacekaj da se LED upali, pa jos malo, da brojac ne bude na nuli.
    await cycles_until_change(dut, limit=2 * half)
    for _ in range(half // 2):
        await FallingEdge(dut.clk)
    assert int(dut.led.value) == 1

    dut.rst.value = 1
    await FallingEdge(dut.clk)
    assert int(dut.led.value) == 0, "reset nije ugasio LED"
    dut.rst.value = 0

    # Da brojac nije resetovan, promena bi stigla ranije od punih `half` taktova.
    n = await cycles_until_change(dut, limit=2 * half)
    assert n == half, f"posle reseta: {n} taktova umesto {half}"
