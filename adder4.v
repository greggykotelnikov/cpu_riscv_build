module adder4
(
    input  [3:0] a,
    input  [3:0] b,
    input        cin,
    output [3:0] sum,
    output       cout
);

wire [3:0] c;

full_adder fa0 (a[0], b[0], cin,  sum[0], c[0]);
full_adder fa1 (a[1], b[1], c[0], sum[1], c[1]);
full_adder fa2 (a[2], b[2], c[1], sum[2], c[2]);
full_adder fa3 (a[3], b[3], c[2], sum[3], c[3]);

assign cout = c[3]; 

endmodule