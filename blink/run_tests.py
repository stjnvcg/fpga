"""Kompajlira rtl/blink.sv i pusta cocotb testove iz tb/.

    python run_tests.py          # iz aktiviranog .venv
    pytest run_tests.py          # isto, kroz pytest

Simulator se bira promenljivom SIM (podrazumevano icarus).
"""

import os
import sys
from pathlib import Path

from cocotb_tools.check_results import get_results
from cocotb_tools.runner import get_runner

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "sim_build"

# Na pravoj ploci takt je npr. 12 MHz, pa bi jedan treptaj bio 12 miliona taktova.
# Za simulaciju parametre smanjimo: LED se menja svakih 100 / (2 * 5) = 10 taktova.
SIM_PARAMETERS = {"CLK_HZ": 100, "BLINK_HZ": 5}


def test_blink() -> None:
    # Simulator ucitava testove kao Python modul, pa tb/ mora biti na putanji.
    sys.path.insert(0, str(ROOT / "tb"))

    runner = get_runner(os.getenv("SIM", "icarus"))
    runner.build(
        sources=[ROOT / "rtl" / "blink.sv"],
        hdl_toplevel="blink",
        parameters=SIM_PARAMETERS,
        build_dir=BUILD_DIR,
        timescale=("1ns", "1ps"),
        waves=True,
        always=True,
    )
    results = runner.test(
        hdl_toplevel="blink",
        test_module="test_blink",
        build_dir=BUILD_DIR,
        waves=True,
    )

    # Pod pytest-om runner sam prijavi pad; kad se skripta pokrene direktno, proveravamo ovde.
    _, failed = get_results(results)
    assert failed == 0, f"palo testova: {failed}"


if __name__ == "__main__":
    test_blink()
    print(f"\nSvi testovi prosli. Talasni oblici: {BUILD_DIR / 'blink.fst'}")
