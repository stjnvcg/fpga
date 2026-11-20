"""Kompajlira rtl/uart_tx.sv i pusta cocotb testove iz tb/.

    .\\.venv\\Scripts\\python.exe uart_tx\\run_tests.py     (iz foldera fpga)
"""

import os
import sys
from pathlib import Path

from cocotb_tools.check_results import get_results
from cocotb_tools.runner import get_runner

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "sim_build"

# Na ploči: 12 MHz i 115200 baud = ~104 takta po bitu. U simulaciji ubrzamo: 10 taktova po bitu.
SIM_PARAMETERS = {"CLK_HZ": 1000, "BAUD": 100}


def test_uart_tx() -> None:
    sys.path.insert(0, str(ROOT / "tb"))

    runner = get_runner(os.getenv("SIM", "icarus"))
    runner.build(
        sources=[ROOT / "rtl" / "uart_tx.sv"],
        hdl_toplevel="uart_tx",
        parameters=SIM_PARAMETERS,
        build_dir=BUILD_DIR,
        timescale=("1ns", "1ps"),
        waves=True,
        always=True,
    )
    results = runner.test(
        hdl_toplevel="uart_tx",
        test_module="test_uart_tx",
        build_dir=BUILD_DIR,
        waves=True,
    )

    _, failed = get_results(results)
    assert failed == 0, f"palo testova: {failed}"


if __name__ == "__main__":
    test_uart_tx()
    print(f"\nSvi testovi prosli. Talasni oblici: {BUILD_DIR / 'uart_tx.fst'}")
