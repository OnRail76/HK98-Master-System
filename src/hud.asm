; hud.asm - marcador (filas 0 y 1, fijas sin scroll)

hud_setpos:         ; D = fila, E = columna
    call nt_addr
    jp vram_wr

hud_tile:           ; A = tile (atributo 0)
    out (VDP_DATA),a
    xor a
    out (VDP_DATA),a
    ret

hud_draw_all:
    ld hl,VRAM_NT
    call vram_wr
    ld b,64
.lp:
    ld a,FONT_BASE
    out (VDP_DATA),a
    xor a
    out (VDP_DATA),a
    djnz .lp
    call hud_lives
    call hud_hp
    call hud_ch
    call hud_relays
    call hud_score
    call hud_msg
    xor a
    ld (hud_dirty),a
    ld a,(boss_state)
    or a
    ret z
    ld a,1
    ld (boss_bar_dirty),a
    ret

hud_update:
    ; una seccion por fotograma para no salirse del VBlank
    ld hl,hud_dirty
    bit 4,(hl)
    jr z,.n4
    res 4,(hl)
    jp hud_score
.n4:
    bit 1,(hl)
    jr z,.n1
    res 1,(hl)
    jp hud_hp
.n1:
    bit 2,(hl)
    jr z,.n2
    res 2,(hl)
    jp hud_ch
.n2:
    bit 3,(hl)
    jr z,.n3
    res 3,(hl)
    jp hud_relays
.n3:
    bit 0,(hl)
    jr z,.n0
    res 0,(hl)
    jp hud_lives
.n0:
    bit 5,(hl)
    jr z,.n5
    res 5,(hl)
    jp hud_msg
.n5:
    ld (hl),0
    ld a,(boss_bar_dirty)
    or a
    ret z
    ld hl,(msg_timer)
    ld a,h
    or l
    ret nz
    xor a
    ld (boss_bar_dirty),a
    jp hud_bossbar

hud_lives:
    ld de,$0001
    call hud_setpos
    ld a,T_FACE
    call hud_tile
    ld a,T_X
    call hud_tile
    ld a,(lives)
    add a,'0'
    jp print_char

hud_hp:
    ld de,$0005
    call hud_setpos
    ld a,(hp)
    ld c,a
    ld a,(hp_max)
    ld b,a
    ld e,0
.lp:
    ld a,e
    cp c
    ld a,T_CELL_ON
    jr c,.on
    ld a,T_CELL_OFF
.on:
    call hud_tile
    inc e
    djnz .lp
    ret

hud_ch:
    ld de,$000B
    call hud_setpos
    ld a,T_CH_C
    call hud_tile
    ld a,T_CH_H
    call hud_tile
    ld a,(channel)
    add a,T_CH_1-1
    jp hud_tile

hud_relays:
    ld de,$0010
    call hud_setpos
    ld a,(relay_flags)
    ld c,a
    ld b,3
.lp:
    rrc c
    ld a,T_RELAY_ON
    jr c,.on
    ld a,T_RELAY_OFF
.on:
    call hud_tile
    djnz .lp
    ret

hud_score:
    ld de,$0018
    call hud_setpos
    ld hl,score
    jp print_score

hud_msg:
    ld de,$0101
    call hud_setpos
    ld b,30
.lp:
    ld a,FONT_BASE
    call hud_tile
    djnz .lp
    ld a,(paused)
    or a
    ld hl,msg_pause
    jr nz,.p
    ld hl,(msg_ptr)
.p:
    ld d,1
    jp print_center

msg_pause: db "- PAUSA -",0

hud_bossbar:
    ld de,$0101
    call hud_setpos
    ld b,30
.cl:
    ld a,FONT_BASE
    call hud_tile
    djnz .cl
    call boss_name_ptr
    ld de,$0101
    call print_at
    ld de,$0115
    call hud_setpos
    ; celdas = hp*10/max
    ld a,(boss_hp)
    ld l,a
    ld h,0
    add hl,hl
    ld d,h
    ld e,l
    add hl,hl
    add hl,hl
    add hl,de           ; *10
    ld a,(boss_hp_max)
    ld e,a
    ld d,0
    ld c,0
.dv:
    or a
    sbc hl,de
    jr c,.dd
    inc c
    jr .dv
.dd:
    add hl,de
    ld a,h
    or l
    jr z,.ex
    inc c               ; redondeo hacia arriba
.ex:
    ld b,10
    ld e,0
.lp:
    ld a,e
    cp c
    ld a,T_CELL_ON
    jr c,.on
    ld a,T_CELL_OFF
.on:
    call hud_tile
    inc e
    djnz .lp
    ret

