// Box.asm  (K = 23)
// Box: starts at row 23, 20 rows tall, 64 pixels (4 words) wide.
// First word address = SCREEN + 32*23 = 16384 + 736 = 17120.
// Key pressed -> black box; key released -> box cleared.

(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed?
    @color
    M=0             // white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1            // black (all 16 bits set)

(DRAW)
    @17120
    D=A
    @addr
    M=D             // addr = first word of current row
    @20
    D=A
    @rows
    M=D             // rows left = 20

(ROW)
    @addr
    D=M
    @ptr
    M=D             // ptr = start of this row
    @4
    D=A
    @cols
    M=D             // words left in this row = 4

(COL)
    @color
    D=M
    @ptr
    A=M
    M=D             // RAM[ptr] = color
    @ptr
    M=M+1
    @cols
    M=M-1
    D=M
    @COL
    D;JGT

    @32
    D=A
    @addr
    M=D+M           // next row: addr += 32
    @rows
    M=M-1
    D=M
    @ROW
    D;JGT

    @LOOP
    0;JMP
