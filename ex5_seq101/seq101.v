
module seq101 (
    input  clk,
    input  rst,
    input  din,
    output found
);
    localparam S0 = 2'd0;
    localparam S1 = 2'd1;
    localparam S2 = 2'd2;
    localparam S3 = 2'd3;

    reg [1:0] state;
    reg [1:0] next_state;

    always @(posedge clk) begin
        if (rst)
            state <= S0;
        else
            state <= next_state;
    end

     always @* begin
        next_state = S0;   // placeholder
        
    end

    assign found = (state == S3);
endmodule
