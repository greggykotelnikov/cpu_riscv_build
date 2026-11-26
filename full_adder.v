module full_adder
(
input a,
input b,
input cin,
output sum,
output cout
);

wire prop = a ^ b;   
wire gen  = a & b;   

assign sum  = prop ^ cin;
assign cout = gen ^ (prop & cin);

endmodule