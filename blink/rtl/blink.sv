// blink.sv - LED koji trepce na zadatoj frekvenciji.
//
// Ovo NIJE program koji se izvrsava liniju po liniju. Opisujes hardver:
//   - jedan registar `cnt` (brojac) i jedan registar `led` (flip-flop),
//   - sabirac koji racuna cnt + 1,
//   - komparator koji gleda da li je brojac stigao do kraja.
// Sve to postoji istovremeno i menja stanje samo na rastucoj ivici takta.

`timescale 1ns / 1ps
`default_nettype none  // greska u kucanju imena signala postaje greska, a ne tiha zica

module blink #(
    parameter int unsigned CLK_HZ   = 12_000_000,  // frekvencija takta na ploci
    parameter int unsigned BLINK_HZ = 1            // koliko punih treptaja u sekundi
) (
    input  wire  clk,
    input  wire  rst,  // sinhroni reset, aktivan na 1
    output logic led
);

  // LED menja stanje svakih HALF_PERIOD taktova (pola perioda upaljen, pola ugasen).
  localparam int unsigned HALF_PERIOD = CLK_HZ / (2 * BLINK_HZ);

  // Sirina brojaca: tacno onoliko bita koliko treba da stane HALF_PERIOD - 1.
  // U hardveru svaki bit je flip-flop, pa se ne uzima "int" napamet.
  localparam int unsigned CNT_W = (HALF_PERIOD > 1) ? $clog2(HALF_PERIOD) : 1;

  logic [CNT_W-1:0] cnt;

  // always_ff = "ovo su flip-flopovi". Neblokirajuca dodela (<=) znaci da se
  // sve desne strane izracunaju sa STARIM vrednostima, pa se registri upisu odjednom.
  always_ff @(posedge clk) begin
    if (rst) begin
      cnt <= '0;
      led <= 1'b0;
    end else if (cnt == HALF_PERIOD - 1) begin
      cnt <= '0;
      led <= ~led;
    end else begin
      cnt <= cnt + 1'b1;
    end
  end

endmodule

`default_nettype wire
