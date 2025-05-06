            AND R1, R1, 0
            ADD R1, R1, 3
            ADD R2, R1, 6
            AND R4, R4, 0
            JSR DOUBLE

SIMPLE :    ADD R3, R3, 9

DOUBLE :    ADD R2, R2, 1
            JSR SIMPLE
            RET

str : .FILL 3

.END