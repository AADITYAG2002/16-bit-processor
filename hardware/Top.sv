`timescale 1ns / 100ps
`define DATA_WIDTH 16
`define ADDR_WIDTH 16

module Top (
    input  wire                       clk,
    input  wire                       reset_n,
    output wire                       write,
    output wire                       read,
    output wire                       Halt,
    output wire [`ADDR_WIDTH - 1 : 0] addr,
    inout  wire [`DATA_WIDTH - 1 : 0] data
);

    logic oe;

    Memory mem (
        .write(write),
        .read (read),
        .clk  (clk),
        .oe   (oe),
        .addr (addr[`ADDR_WIDTH-3:0]),
        .data (data)
    );

    Processor u0 (
        .address  (addr),
        .data     (data),
        .read_mem (read),
        .write_mem(write),
        .reset_n  (reset_n),
        .Halt     (Halt),
        .clk      (clk)
    );

    assign oe = (addr[`ADDR_WIDTH-1 : `ADDR_WIDTH-2] == 'h0);

endmodule
