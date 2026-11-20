"""cocotb testovi za rtl/uart_tx.sv.

Test igra ulogu prijemnika: gleda liniju `tx`, hvata početak start bita, pa uzorkuje
svaki bit na sredini njegovog trajanja (isto što radi pravi UART prijemnik).
"""

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge

CLK_PERIOD_NS = 10


def clks_per_bit(dut) -> int:
    clk_hz, baud = int(dut.CLK_HZ.value), int(dut.BAUD.value)
    return (clk_hz + baud // 2) // baud


async def wait_cycles(dut, n: int) -> None:
    for _ in range(n):
        await FallingEdge(dut.clk)


async def reset(dut) -> None:
    cocotb.start_soon(Clock(dut.clk, CLK_PERIOD_NS, unit="ns").start())
    dut.rst.value = 1
    dut.valid.value = 0
    dut.data.value = 0
    for _ in range(3):
        await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst.value = 0


async def send(dut, byte: int) -> None:
    """Sačekaj ready, pa predaj bajt jednim taktom valid=1."""
    while int(dut.ready.value) == 0:
        await FallingEdge(dut.clk)
    dut.data.value = byte
    dut.valid.value = 1
    await FallingEdge(dut.clk)
    dut.valid.value = 0


async def receive(dut) -> int:
    """Dekoduj jedan bajt sa linije. Pada ako okvir nije ispravan."""
    cpb = clks_per_bit(dut)

    while int(dut.tx.value) == 1:  # čekaj početak start bita
        await FallingEdge(dut.clk)

    await wait_cycles(dut, cpb // 2)  # sredina start bita
    assert int(dut.tx.value) == 0, "start bit nije 0"

    byte = 0
    for i in range(8):
        await wait_cycles(dut, cpb)
        byte |= int(dut.tx.value) << i  # LSB prvi

    await wait_cycles(dut, cpb)
    assert int(dut.tx.value) == 1, "stop bit nije 1"
    return byte


@cocotb.test()
async def line_idles_high(dut):
    """Bez slanja linija stoji na 1, a modul je spreman."""
    await reset(dut)
    for _ in range(50):
        await FallingEdge(dut.clk)
        assert int(dut.tx.value) == 1
        assert int(dut.ready.value) == 1


@cocotb.test()
async def sends_single_byte(dut):
    """Poslat bajt se na liniji dekoduje u isti bajt."""
    await reset(dut)
    rx = cocotb.start_soon(receive(dut))
    await send(dut, 0xA5)
    assert await rx == 0xA5


@cocotb.test()
async def bit_time_is_exact(dut):
    """Start bit traje tačno CLKS_PER_BIT taktova (0x01: posle start bita sledi 1)."""
    cpb = clks_per_bit(dut)
    await reset(dut)
    await send(dut, 0x01)

    n = 0
    while int(dut.tx.value) == 1:  # start bit počinje
        await FallingEdge(dut.clk)
    while int(dut.tx.value) == 0:
        await FallingEdge(dut.clk)
        n += 1
    assert n == cpb, f"start bit je trajao {n} taktova umesto {cpb}"


@cocotb.test()
async def busy_while_sending(dut):
    """Dok traje slanje ready je 0, a posle stop bita se vraća na 1."""
    cpb = clks_per_bit(dut)
    await reset(dut)
    await send(dut, 0xFF)
    for _ in range(10 * cpb - 2):
        await FallingEdge(dut.clk)
        assert int(dut.ready.value) == 0, "ready je 1 usred slanja"
    await wait_cycles(dut, 4)
    assert int(dut.ready.value) == 1, "ready se nije vratio posle slanja"


@cocotb.test()
async def sends_many_bytes_back_to_back(dut):
    """Niz nasumičnih bajtova (plus krajnji slučajevi) stiže tačno i redom."""
    await reset(dut)
    payload = [0x00, 0xFF, 0x55, 0xAA, 0x01, 0x80] + [random.randrange(256) for _ in range(20)]

    async def sender():
        for b in payload:
            await send(dut, b)

    cocotb.start_soon(sender())
    got = [await receive(dut) for _ in payload]
    assert got == payload, f"poslato {payload}, primljeno {got}"
