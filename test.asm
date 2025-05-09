            LD R5, str
            AND R1, R1, 0
            ADD R1, R1, 3
            ADD R2, R1, 6
            AND R4, R4, 0
            JSR DOUBLE

DOUBLE :    ADD R2, R2, 1
            RET

str : .FILL 3

.END