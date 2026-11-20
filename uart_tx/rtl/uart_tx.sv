// uart_tx.sv - UART predajnik, format 8N1 (1 start bit, 8 bita podataka, bez parnosti, 1 stop bit).
//
// Linija miruje na 1. Slanje bajta izgleda ovako (LSB ide prvi):
//
//   idle  START  D0 D1 D2 D3 D4 D5 D6 D7  STOP  idle
//    1      0    .  .  .  .  .  .  .  .    1     1
//
// Ovo je mašina stanja (FSM): u svakom trenutku modul je u tačno jednom od četiri stanja,
// a brojač `clk_cnt` meri koliko je taktova trajao tekući bit.

`timescale 1ns / 1ps
`default_nettype none

module uart_tx #(
    parameter int unsigned CLK_HZ = 12_000_000,
    parameter int unsigned BAUD   = 115_200
) (
    input  wire       clk,
    input  wire       rst,    // sinhroni reset, aktivan na 1
    input  wire [7:0] data,   // bajt za slanje
    input  wire       valid,  // 1 na jedan takt dok je ready=1 => prihvati `data`
    output logic      ready,  // 1 kad modul može da primi novi bajt
    output logic      tx      // serijska linija
);

  // Koliko taktova traje jedan bit. Zaokruženo, jer CLK_HZ/BAUD retko izađe ceo broj.
  localparam int unsigned CLKS_PER_BIT = (CLK_HZ + BAUD / 2) / BAUD;
  localparam int unsigned CNT_W = (CLKS_PER_BIT > 1) ? $clog2(CLKS_PER_BIT) : 1;

  typedef enum logic [1:0] {
    S_IDLE,
    S_START,
    S_DATA,
    S_STOP
  } state_t;

  state_t           state;
  logic [CNT_W-1:0] clk_cnt;
  logic [2:0]       bit_idx;
  logic [7:0]       shreg;

  wire bit_done = (clk_cnt == CNT_W'(CLKS_PER_BIT - 1));

  assign ready = (state == S_IDLE);

  always_ff @(posedge clk) begin
    if (rst) begin
      state   <= S_IDLE;
      tx      <= 1'b1;
      clk_cnt <= '0;
      bit_idx <= '0;
      shreg   <= '0;
    end else begin
      case (state)
        S_IDLE: begin
          tx <= 1'b1;
          if (valid) begin
            shreg   <= data;
            clk_cnt <= '0;
            tx      <= 1'b0;  // start bit
            state   <= S_START;
          end
        end

        S_START: begin
          if (bit_done) begin
            clk_cnt <= '0;
            bit_idx <= '0;
            tx      <= shreg[0];
            state   <= S_DATA;
          end else begin
            clk_cnt <= clk_cnt + 1'b1;
          end
        end

        S_DATA: begin
          if (bit_done) begin
            clk_cnt <= '0;
            shreg   <= shreg >> 1;
            if (bit_idx == 3'd7) begin
              tx    <= 1'b1;  // stop bit
              state <= S_STOP;
            end else begin
              tx      <= shreg[1];  // sledeći bit (shreg se pomera tek sad)
              bit_idx <= bit_idx + 1'b1;
            end
          end else begin
            clk_cnt <= clk_cnt + 1'b1;
          end
        end

        S_STOP: begin
          if (bit_done) begin
            clk_cnt <= '0;
            state   <= S_IDLE;
          end else begin
            clk_cnt <= clk_cnt + 1'b1;
          end
        end

        default: state <= S_IDLE;
      endcase
    end
  end

endmodule

`default_nettype wire
