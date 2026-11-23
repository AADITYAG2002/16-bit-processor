MOV SP, 0xF

CALL func
MOV R5, R2

HLT


func:
    MOV R1, 5
    ADD 6
    MOV R2, R1
    RET
