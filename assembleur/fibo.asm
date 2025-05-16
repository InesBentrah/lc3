            LD R0, N
            JSR FIB

FIB:        ST R1, val0
            ST R2, val1
            ST R3, val2
            AND R1, R0, 0
            ADD R1, R1, 1
            BRz FIB_BASE
            ADD R1, R0, -1
            BRZ FIB_BASE

            ADD R0, R0, -1
            JSR FIB
            STR R0, R6, 0
            ADD R0, R0, -1
            JSR FIB
            LDR R1, R6, 0
            ADD R0, R0, R1
            BR FIB_END

FIB_BASE:   AND R0, R0, 0
            ADD R0, R0, 1

FIB_END :   LD R1, val0
            LD R2, val1
            LD R3, val2
            RET

val0:       .BLKW 1
val1:       .BLKW 1
val2:       .BLKW 1
N:          .FILL 10

.END
