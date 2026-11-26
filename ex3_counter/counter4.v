// Exercise 3: 4-bit counter with synchronous reset and enable
//
// On every rising edge of clk:
//   if rst is 1        : count becomes 0
//   else if en is 1    : count becomes count + 1   (15 wraps round to 0)
//   else               : count keeps its value
module counter4 (
    input            clk,
    input            rst,
    input            en,
    output reg [3:0] count
);
    always @(posedge clk) begin

        if (rst)
            count <= 4'b0000
        else if (en)
            count <= count + 1
        // TODO: write the if / else if described above, using <=.
        // Hint: 4'd1 is the 4-bit number one. A 4-bit value wraps by itself.
    end
endmodule
