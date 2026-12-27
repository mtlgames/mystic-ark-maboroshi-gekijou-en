; Replace the sprite loop in place. The two packet pools and OT are unchanged.
.psx
.open "SLPM_861.47", 0xf800
.org 0x2c6a0
.area 0x2c81c-0x2c6a0, 0
    lw t0,0x758(gp)
    addiu a3,s2,4
    lb t0,0x30(t0)
    addiu t1,zero,7800
    multu t0,t1
    addiu t0,s2,0x310
    lui t2,0xff
    ori t2,t2,0xffff
    move t3,zero
    move s1,zero
    addiu t4,zero,10
    mflo v0
    addu t0,t0,v0
    addu t1,t0,t1
    addiu s0,s2,0x310
cell:
    lhu t5,0(a3)
    move t6,zero
    beq t5,zero,next
    srl t7,t5,12
    sll t7,t7,1
    addu t7,t7,sp
    lhu t7,0x50(t7)
    andi t5,t5,0xfff
    sltiu v0,t5,0x600
    bne v0,zero,draw
    nop
    andi t6,t5,63
    ori t6,t6,0x400
    srl t5,t5,6
    ori t5,t5,0x400
draw:
    beq t0,t1,finish
    andi a0,t5,0x1ff
    addiu v0,zero,21
    divu zero,a0,v0
    sh t3,8(t0)
    sh t4,10(t0)
    sh t7,14(t0)
    srl t8,t5,9
    sll t8,t8,2
    addu t8,t8,sp
    lw t8,0x34(t8)
    mfhi v0
    mflo v1
    sll a0,v0,1
    addu a0,a0,v0
    sll a0,a0,2
    sb a0,12(t0)
    sll a0,v1,3
    subu a0,a0,v1
    sll a0,a0,1
    sb a0,13(t0)
    lw a0,0(t8)
    lui v0,0x0400
    and v1,a0,t2
    or v1,v1,v0
    sw v1,0(t0)
    lui v0,0xff00
    and a0,a0,v0
    or a0,a0,t0
    sw a0,0(t8)
    addiu t0,t0,20
    beq t6,zero,next
    move t5,t6
    addiu t3,t3,6
    j draw
    move t6,zero
next:
    ; Recompute x from the cell counter even after drawing a right half.
    addiu s1,s1,12
    sltiu v0,s1,312
    bne v0,zero,same_row
    move t3,s1
    move s1,zero
    move t3,zero
    addiu t4,t4,16
same_row:
    addiu a3,a3,2
    bne a3,s0,cell
    nop
finish:
    j 0x2c81c
    nop
.endarea
.close
