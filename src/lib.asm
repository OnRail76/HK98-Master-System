; lib.asm - rutinas de bajo nivel: VDP, texto, mando, aleatorios, BCD

; ------------------------------------------------------------ VDP
; vdp_reg: A = valor, B = registro
vdp_reg:
    out (VDP_CTRL),a
    ld a,b
    or $80
    out (VDP_CTRL),a
    ret

; vram_wr: prepara escritura en VRAM en HL
vram_wr:
    ld a,l
    out (VDP_CTRL),a
    ld a,h
    or $40
    out (VDP_CTRL),a
    ret

; load_vram: HL = origen, DE = destino VRAM, BC = longitud (pantalla apagada o VBlank)
load_vram:
    ex de,hl
    call vram_wr
    ex de,hl
.lp:
    ld a,(hl)
    out (VDP_DATA),a
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,.lp
    ret

; fill_vram: HL = destino, BC = longitud, A = valor
fill_vram:
    push af
    call vram_wr
    pop de
.lp:
    ld a,d
    out (VDP_DATA),a
    dec bc
    ld a,b
    or c
    jr nz,.lp
    ret

; load_pal: HL = origen, B = numero de colores, A = indice inicial
load_pal:
    out (VDP_CTRL),a
    ld a,$C0
    out (VDP_CTRL),a
    ld c,VDP_DATA
    otir
    ret

; pal_to_buf: HL = 16 colores -> pal_buf (fondo) y marca subida
pal_bg_to_buf:
    ld de,pal_buf
    ld bc,16
    ldir
    ld a,1
    ld (pal_dirty),a
    ret

pal_spr_to_buf:
    ld de,pal_buf+16
    ld bc,16
    ldir
    ld a,1
    ld (pal_dirty),a
    ret

display_off:
    ld a,$A0
    ld b,1
    jp vdp_reg

display_on:
    ld a,$E0
    ld b,1
    jp vdp_reg

; clear_nt: rellena la nametable con el tile A (atributo 0)
clear_nt:
    ld e,a
    ld hl,VRAM_NT
    call vram_wr
    ld bc,32*24
.lp:
    ld a,e
    out (VDP_DATA),a
    xor a
    out (VDP_DATA),a
    dec bc
    ld a,b
    or c
    jr nz,.lp
    ret

; hide_sprites: vacia el buffer SAT (y lo sube si la pantalla esta apagada)
hide_sprites:
    xor a
    ld (spr_n),a
    ld a,$D0
    ld (sat_y),a
    ret

upload_sat:
    ld hl,VRAM_SAT
    call vram_wr
    ld a,(spr_n)
    or a
    jr z,.term
    ld b,a
    ld c,VDP_DATA
    ld hl,sat_y
    otir
    ld a,(spr_n)
    cp 64
    jr z,.xn
.term:
    ld a,$D0
    out (VDP_DATA),a
.xn:
    ld a,(spr_n)
    or a
    ret z
    ld hl,VRAM_SAT+128
    call vram_wr
    ld a,(spr_n)
    add a,a
    ld b,a
    ld c,VDP_DATA
    ld hl,sat_xn
    otir
    ret

upload_pal:
    ld a,(pal_dirty)
    or a
    ret z
    xor a
    ld (pal_dirty),a
    ld hl,pal_buf
    ld b,32
    xor a
    jp load_pal

; ------------------------------------------------------------ sprites
; add_spr: D = y pantalla, E = x pantalla, tile en spr_tile_tmp. Conserva BC, DE, HL.
add_spr:
    push hl
    push bc
    ld a,(spr_n)
    cp 64
    jr nc,.full
    ld c,a
    ld b,0
    ld hl,sat_y
    add hl,bc
    ld a,d
    dec a
    ld (hl),a
    ld hl,sat_xn
    add hl,bc
    add hl,bc
    ld (hl),e
    inc hl
    ld a,(spr_tile_tmp)
    ld (hl),a
    ld hl,spr_n
    inc (hl)
.full:
    pop bc
    pop hl
    ret

; put8: HL = x pantalla con signo (16 bits), D = y, C = tile. Recorta. Conserva HL, D, C.
put8:
    ld a,h
    or a
    ret nz
    ld a,d
    cp 16
    ret c
    cp 192
    ret nc
    ld e,l
    ld a,c
    ld (spr_tile_tmp),a
    jp add_spr

; put16: HL = x pantalla con signo, D = y, C = tile base (orden: si, sd, ii, id)
put16:
    ld (p16_x),hl
    ld a,c
    ld (p16_t),a
    call put8
    ld hl,(p16_x)
    ld bc,8
    add hl,bc
    ld a,(p16_t)
    inc a
    ld c,a
    call put8
    ld a,d
    add a,8
    ld d,a
    ld a,(p16_t)
    add a,3
    ld c,a
    call put8
    ld hl,(p16_x)
    dec c
    jp put8

end_sprites:
    ld a,(spr_n)
    cp 64
    ret nc
    ld l,a
    ld h,0
    ld bc,sat_y
    add hl,bc
    ld (hl),$D0
    ret

; ------------------------------------------------------------ texto
; nt_addr: D = fila, E = columna -> HL = direccion VRAM de la nametable
nt_addr:
    ld l,d
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl       ; fila*32
    ld a,e
    add a,l
    ld l,a
    jr nc,.n
    inc h
.n:
    add hl,hl       ; *2
    ld bc,VRAM_NT
    add hl,bc
    ret

; print_at: HL = cadena (0 = fin), D = fila, E = columna
print_at:
    push hl
    call nt_addr
    call vram_wr
    pop hl
print_cont:
.lp:
    ld a,(hl)
    or a
    ret z
    inc hl
    push hl
    ld l,a
    ld h,0
    ld bc,font_map
    add hl,bc
    ld l,(hl)
    ld h,0
    ld bc,(font_ofs)
    add hl,bc
    ld a,l
    out (VDP_DATA),a
    ld a,(text_attr)
    or h
    out (VDP_DATA),a
    pop hl
    jr .lp

; print_center: HL = cadena, D = fila (centra en 32 columnas)
print_center:
    push hl
    ld b,0
.cnt:
    ld a,(hl)
    or a
    jr z,.done
    inc b
    inc hl
    jr .cnt
.done:
    ld a,32
    sub b
    srl a
    ld e,a
    pop hl
    jp print_at

; print_char: A = caracter (en posicion VRAM ya preparada). Conserva BC, DE, HL.
print_char:
    push hl
    push bc
    ld l,a
    ld h,0
    ld bc,font_map
    add hl,bc
    ld l,(hl)
    ld h,0
    ld bc,(font_ofs)
    add hl,bc
    ld a,l
    out (VDP_DATA),a
    ld a,(text_attr)
    or h
    out (VDP_DATA),a
    pop bc
    pop hl
    ret

; print_bcd: HL = puntero a B bytes BCD (alto primero), escribe 2*B cifras
print_bcd:
.lp:
    ld a,(hl)
    rrca
    rrca
    rrca
    rrca
    and $0F
    add a,'0'
    call print_char
    ld a,(hl)
    and $0F
    add a,'0'
    call print_char
    inc hl
    djnz .lp
    ret

; print_score: HL = 3 bytes BCD (puntos/10); imprime 6 cifras en la posicion preparada
print_score:
    ld a,(hl)
    and $0F
    add a,'0'
    call print_char
    inc hl
    ld b,2
    call print_bcd
    ld a,'0'
    jp print_char

; ------------------------------------------------------------ mando
read_input:
    in a,(JOY_PORT)
    cpl
    and $3F
    ld b,a
    ld a,(joy)
    ld (joy_prev),a
    cpl
    and b
    ld (joy_new),a
    ld a,b
    ld (joy),a
    ret

; ------------------------------------------------------------ aleatorio (xorshift 16)
rand:
    push hl
    ld hl,(rnd_seed)
    ld a,h
    rra
    ld a,l
    rra
    xor h
    ld h,a
    ld a,l
    rra
    ld a,h
    rra
    xor l
    ld l,a
    xor h
    ld h,a
    ld (rnd_seed),hl
    pop hl
    ret

; ------------------------------------------------------------ BCD
; add_score: DE = BCD de 4 cifras (puntos/10)
add_score:
    ld hl,score+2
    ld a,(hl)
    add a,e
    daa
    ld (hl),a
    dec hl
    ld a,(hl)
    adc a,d
    daa
    ld (hl),a
    dec hl
    ld a,(hl)
    adc a,0
    daa
    ld (hl),a
    jr nc,.ok
    ld a,$99
    ld (score),a
    ld (score+1),a
    ld (score+2),a
.ok:
    ld hl,hud_dirty
    set 4,(hl)
    ret

; update_hiscore: si score > hiscore lo copia
update_hiscore:
    ld hl,score
    ld de,hiscore
    ld b,3
.lp:
    ld a,(de)
    cp (hl)
    jr c,.copy
    ret nz
    inc hl
    inc de
    djnz .lp
    ret
.copy:
    ld hl,score
    ld de,hiscore
    ld bc,3
    ldir
    ret

; ------------------------------------------------------------ esperar VBlank
wait_vbl:
    ld hl,vbl_flag
.w:
    halt
    ld a,(hl)
    or a
    jr z,.w
    ld (hl),0
    ld hl,(frame_lo)
    inc hl
    ld (frame_lo),hl
    ret
