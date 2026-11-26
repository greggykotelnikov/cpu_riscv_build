// Exercise 4: 4-bit shift register
//
// On every rising edge of clk:
//   if rst is 1        : q becomes 0000
//   else if en is 1    : every bit moves up one place (q[0] -> q[1] -> q[2] -> q[3]),
//                        the old q[3] falls off the end, and din becomes the new q[0]
//   else               : q keeps its value
//
// Example: q = 0011, din = 1  ->  q = 0111.
// Hint: {q[2:0], din} glues three bits of q and din together into 4 bits.
module shift4 (
    input            clk,
    input            rst,
    input            en,
    input            din,
    output reg [3:0] q
);
    always @(posedge clk) begin
        // TODO: write the if / else if described above, using <=.
        if (rst)
            q <= 4'b0000
        else if (en)
            q[1] <= q[0]
            q[2] <= q[1]
            q[3] <= q[2]
            q[0] <= din
    end
endmodule
