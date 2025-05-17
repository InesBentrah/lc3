            ADD R1,R2,4
            AND R1,R1,3
            NOT R0,R0

            BR saut
            LD R5, str
            AND R1, R1, 0
            ADD R1, R1, 3
            ADD R2, R1, 6
            
saut:       
            JSR DOUBLE
            LD R5,str
            ST R5,str2
            LD R1,str2

DOUBLE :    ADD R2, R2, 1
            RET

str : .FILL 3
str2:  .FILL 6

.END