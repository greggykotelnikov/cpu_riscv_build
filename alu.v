module alu 
(
    input a,
    input b,
    input [1:0] op,
    output reg result
);

   
    wire y_and;
    wire y_or;
    wire y_not;
    wire y_xor;

    and_gate u0 (.a(a), .b(b), .y(y_and));
    or_gate  u1 (.a(a), .b(b), .y(y_or));
    not_gate u2 (.a(a),        .y(y_not));
    xor_gate u3 (.a(a), .b(b), .y(y_xor));

    always @(*) begin
        case (op)
            2'b00: result = y_and;
            2'b01: result = y_or;
            2'b10: result = y_xor;
            2'b11: result = y_not;
        endcase
    end

endmodule
