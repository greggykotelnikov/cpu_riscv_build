module reg4 (
    input            clk,
    input            rst,
    input            en,
    input      [3:0] d,
    output reg [3:0] q
);
    /* D-flop, sync reset */
    always_ff @(posedge clk) begin
        if (rst)
            q <= 4'b0000;
        else if (en)
            q <= d;
    end

    /* D-flop, async reset */
    always_ff @(posedge clk or posedge rst) begin
        if (rst)
            q <= 4'b0000;
        else if (en)
            q <= d;
    end
    
endmodule



