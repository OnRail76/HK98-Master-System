; ======================================================================
;  HONG KONG 98: EL AÑO QUE NO EXISTIÓ  -  Sega Master System
;  (c) 2026 Tony C. Ware - V1.0
;  Historia, guion y direccion: Tony C. Ware
;  Ensamblar con tools/z80asm.py (ver LEEME). ROM de 256 KB, mapper Sega.
;  Bancos: 0-1 codigo | 2 titulo | 3 comun (Wong, casa) | 4-8 fases 1-5 | 9-10 final
; ======================================================================

    include "ram.inc"
    include "../build/gen/defs.inc"
    include "levels.inc"

    org $0000
    di
    im 1
    ld sp,$DFF0
    jp init

    org $0038
irq_handler:
    push af
    in a,(VDP_CTRL)
    ld a,1
    ld (vbl_flag),a
    pop af
    ei
    reti

    org $0066
nmi_handler:
    push af
    ld a,1
    ld (nmi_flag),a
    pop af
    retn

    org $0080
init:
    xor a
    ld ($FFFC),a
    ld ($FFFD),a
    inc a
    ld ($FFFE),a
    inc a
    ld ($FFFF),a
    ld hl,$C000
    ld de,$C001
    ld bc,$1FEF
    ld (hl),0
    ldir
    ld hl,vdp_init_tbl
    ld b,0
.r:
    ld a,(hl)
    push bc
    call vdp_reg
    pop bc
    inc hl
    inc b
    ld a,b
    cp 11
    jr nz,.r
    ld hl,0
    ld bc,$4000
    xor a
    call fill_vram
    call snd_stop
    ld hl,$1998
    ld (rnd_seed),hl
    ld a,$05            ; record inicial 5000
    ld (hiscore+1),a
    ld a,ST_TITLE
    call set_state
    ei

main_loop:
    call wait_vbl
    call vbl_tasks
    call read_input
    ld a,(paused)
    or a
    call z,sound_update
    ld a,(game_state)
    add a,a
    ld l,a
    ld h,0
    ld de,state_upd
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    call call_hl
    jr main_loop

vdp_init_tbl:
    db $26,$A0,$FF,$FF,$FF,$FF,$FF,$00,$00,$00,$FF

; ------------------------------------------------------------------ VBlank
vbl_tasks:
    call upload_sat
    call upload_pal
    ld a,(vbl_mode)
    or a
    ret z
    ld a,(scroll_x)
    ld b,8
    call vdp_reg
    ld a,(col_pending)
    or a
    call nz,draw_col_vram
    ld hl,(wong_upload)
    ld a,h
    or l
    call nz,upload_wong
    ld a,(patch_n)
    or a
    jp nz,do_patches        ; con parches no hay marcador este fotograma
    ld a,(hud_dirty)
    ld b,a
    ld a,(boss_bar_dirty)
    or b
    call nz,hud_update
    ret

; ------------------------------------------------------------------ estados
set_state:
    ld (game_state),a
    ld hl,0
    ld (state_timer),hl
    add a,a
    ld l,a
    ld h,0
    ld de,state_init
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    jp (hl)

state_init:
    dw st_title_init, st_intro_init, st_card_init, play_init, st_over_init, st_clear_init, st_end_init
state_upd:
    dw st_title_upd, st_intro_upd, st_card_upd, st_play_upd, st_over_upd, st_clear_upd, st_end_upd

tick_timer:         ; HL = state_timer + 1
    ld hl,(state_timer)
    inc hl
    ld (state_timer),hl
    ret

; ------------------------------------------------------------------ pantallas de texto
text_screen:
    call display_off
    xor a
    ld (vbl_mode),a
    ld a,$26
    ld b,0
    call vdp_reg
    xor a
    ld b,8
    call vdp_reg
    ld hl,font_game
    ld de,FONT_BASE*32
    ld bc,FONT_COUNT*32
    call load_vram
    ld a,FONT_BASE
    call clear_nt
    ld hl,pal_text
    call pal_bg_to_buf
    ld hl,pal_spr
    call pal_spr_to_buf
    call upload_pal
    ld hl,0
    ld (font_ofs),hl
    xor a
    ld (text_attr),a
    call hide_sprites
    jp upload_sat

; print_lines: HL = lista de (fila, atributo, cadena 0)... terminada en 255
print_lines:
.lp:
    ld a,(hl)
    cp 255
    ret z
    ld d,a
    inc hl
    ld a,(hl)
    ld (text_attr),a
    inc hl
    push hl
    call print_center
    pop hl
.sk:
    ld a,(hl)
    inc hl
    or a
    jr nz,.sk
    jr .lp

; ---------------- TITULO
st_title_init:
    call display_off
    xor a
    ld (vbl_mode),a
    ld (cheat),a
    ld (cheat_step),a
    ld (up_count),a
    inc a
    ld (stage_sel),a
    call snd_stop
    ld a,2
    ld ($FFFF),a
    ld a,$26
    ld b,0
    call vdp_reg
    xor a
    ld b,8
    call vdp_reg
    ld hl,title_tiles
    ld de,0
    ld bc,TITLE_NTILES*32
    call load_vram
    ld hl,title_font
    ld de,TITLE_FONT*32
    ld bc,(448-TITLE_FONT)*32
    call load_vram
    ld hl,title_map
    ld de,VRAM_NT
    ld bc,TITLE_ROWS*64
    call load_vram
    ld bc,(24-TITLE_ROWS)*32
.f:
    ld a,TITLE_FONT&255
    out (VDP_DATA),a
    ld a,TITLE_FONT>>8
    out (VDP_DATA),a
    dec bc
    ld a,b
    or c
    jr nz,.f
    ld hl,title_pal
    call pal_bg_to_buf
    ld hl,pal_spr
    call pal_spr_to_buf
    call upload_pal
    ld hl,TITLE_FONT-FONT_BASE
    ld (font_ofs),hl
    xor a
    ld (text_attr),a
    ld hl,title_lines
    call print_lines
    ld hl,score
    ld de,$1608
    push hl
    call nt_addr
    call vram_wr
    pop hl
    ld hl,txt_record
    call print_cont
    ld hl,hiscore
    call print_score
    call title_diff
    call hide_sprites
    call upload_sat
    ld a,MUS_TITLE
    call snd_play
    jp display_on

title_lines:
    db 23,0,"© 2026 TONY C. WARE   V1.0",0
    db 255
txt_record: db "RÉCORD ",0
txt_start:  db "PULSA 1 PARA EMPEZAR",0
txt_blank:  db "                    ",0
txt_cheat:  db "MODO INVENCIBLE",0
txt_stage:  db "EMPEZAR EN FASE n",0,0
diff_names:
    dw dn0,dn1,dn2
dn0: db "<   NORMAL   >",0
dn1: db "<   DIFÍCIL  >",0
dn2: db "<  PESADILLA >",0

title_diff:
    ld a,(difficulty)
    add a,a
    ld l,a
    ld h,0
    ld de,diff_names
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ld d,19
    jp print_center

st_title_upd:
    call tick_timer
    ; el 98 de neon palpita (color 7 de la paleta)
    ld a,(frame_lo)
    and 7
    jr nz,.nn
    ld a,(frame_lo)
    rrca
    rrca
    rrca
    and 3
    ld l,a
    ld h,0
    ld de,title_neon
    add hl,de
    ld a,(hl)
    ld (pal_buf+7),a
    ld a,1
    ld (pal_dirty),a
.nn:
    ; parpadeo
    ld a,(frame_lo)
    and 31
    jr nz,.nb
    ld a,(frame_lo)
    and 32
    ld hl,txt_start
    jr z,.pb
    ld hl,txt_blank
.pb:
    ld d,20
    call print_center
.nb:
    ld a,(joy_new)
    or a
    ret z
    ld c,a
    ; dificultad
    bit J_LEFT,c
    jr z,.nl
    ld a,(difficulty)
    or a
    jr z,.nl
    dec a
    ld (difficulty),a
    call title_diff
    ld a,SFX_PICKUP
    call sfx_play
    ld a,(joy_new)
    ld c,a
.nl:
    bit J_RIGHT,c
    jr z,.nr
    ld a,(difficulty)
    cp 2
    jr z,.nr
    inc a
    ld (difficulty),a
    call title_diff
    ld a,SFX_PICKUP
    call sfx_play
    ld a,(joy_new)
    ld c,a
.nr:
    ; selector de fase oculto: arriba x3 (y cada arriba mas avanza la fase)
    bit J_UP,c
    jr z,.nu
    ld hl,up_count
    inc (hl)
    ld a,(hl)
    cp 3
    jr c,.nu
    ld a,(up_count)
    cp 3
    jr z,.show
    ld a,(stage_sel)
    inc a
    cp 6
    jr c,.ss
    ld a,1
.ss:
    ld (stage_sel),a
.show:
    ld hl,txt_stage
    ld de,txt_buf
    ld bc,20
    ldir
    ld a,(stage_sel)
    add a,'0'
    ld (txt_buf+16),a
    ld hl,txt_buf
    ld d,18
    call print_center
    ld a,SFX_PICKUP
    call sfx_play
    ld a,(joy_new)
    ld c,a
.nu:
    ; truco: abajo, abajo, disparo
    bit J_DOWN,c
    jr z,.nd
    ld a,(cheat_step)
    cp 2
    jr nc,.nd2
    inc a
    ld (cheat_step),a
    jr .nd2
.nd:
    ld a,c
    and (1<<J_B1)
    jr nz,.nd2
    xor a
    ld (cheat_step),a
.nd2:
    bit J_B1,c
    jr nz,.start
    bit J_B2,c
    ret z
    xor a
    ld (cheat_step),a
    jr .go
.start:
    ld a,(cheat_step)
    cp 2
    jr nz,.go
    ld a,1
    ld (cheat),a
    ld a,SFX_CHEAT
    call sfx_play
    ld hl,txt_cheat
    ld d,18
    call print_center
    ; pequena pausa para que se vea
    ld b,40
.w:
    push bc
    call wait_vbl
    call sound_update
    pop bc
    djnz .w
.go:
    call new_game
    ld a,ST_INTRO
    jp set_state

new_game:
    xor a
    ld (score),a
    ld (score+1),a
    ld (score+2),a
    ld (relay_flags),a
    ld (relay_count),a
    ld (gate_open),a
    ld (arena_lock),a
    ld (boss_state),a
    ld hl,0
    ld (level_frames),hl
    ld (level_secs),hl
    ld a,3
    ld (lives),a
    ld (continues),a
    ld a,(difficulty)
    ld b,a
    ld a,4
    sub b
    ld (hp_max),a
    ld a,(stage_sel)
    or a
    jr nz,.sl
    inc a
.sl:
    ld (cur_level),a
; start_level: estado inicial de la fase actual
start_level:
    call page_level
    xor a
    ld (relay_flags),a
    ld (relay_count),a
    ld (gate_open),a
    ld (arena_lock),a
    ld (boss_state),a
    ld hl,0
    ld (level_frames),hl
    ld (level_secs),hl
    ld a,(lv1_checkpoints)
    ld (checkpoint),a
    ret

; ---------------- INTRO
st_intro_init:
    call text_screen
    ld hl,intro_lines
    call print_lines
    jp display_on

intro_lines:
    db 2,8,"HONG KONG, 1998.",0
    db 4,0,"LOS CALENDARIOS SE HAN PARADO",0
    db 5,0,"Y LA TELE REPITE EL MISMO DÍA.",0
    db 7,0,"UN SISTEMA CREADO PARA EMITIR",0
    db 8,0,"PUBLICIDAD EN TODOS LOS",0
    db 9,0,"CANALES EMITE AHORA",0
    db 10,0,"REALIDADES ALTERNATIVAS.",0
    db 12,0,"WONG, TÉCNICO DE TELEVISORES",0
    db 13,0,"SIN UN DÓLAR EN EL BOLSILLO,",0
    db 14,0,"PUEDE CAMBIAR DE CANAL",0
    db 15,0,"LA PROPIA REALIDAD.",0
    db 17,0,"NO HAY SERVICIO TÉCNICO",0
    db 18,0,"AL QUE LLAMAR.",0
    db 21,8,"PULSA 1",0
    db 255

st_intro_upd:
    call tick_timer
    ld de,720
    or a
    sbc hl,de
    jr nc,.go
    ld hl,(state_timer)
    ld de,40
    or a
    sbc hl,de
    ret c
    ld a,(joy_new)
    and (1<<J_B1)|(1<<J_B2)
    ret z
.go:
    ld a,ST_CARD
    jp set_state

; ---------------- TARJETA DE FASE
st_card_init:
    call snd_stop
    call text_screen
    ld a,(cur_level)
    dec a
    add a,a
    ld l,a
    ld h,0
    ld de,card_tbl
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    call print_lines
    ld hl,card_common
    call print_lines
    jp display_on

card_tbl: dw card1,card2,card3,card4,card5
card1:
    db 9,8,"FASE 1",0
    db 12,0,"CALLE DE LOS",0
    db 13,0,"MIL ANUNCIOS",0
    db 255
card2:
    db 9,8,"FASE 2",0
    db 12,0,"METRO DE LOS",0
    db 13,0,"DESAPARECIDOS",0
    db 15,0,"LA SEÑAL BAJA AL SUBSUELO",0
    db 255
card3:
    db 9,8,"FASE 3",0
    db 12,0,"GRAN CENTRO",0
    db 13,0,"COMERCIAL",0
    db 15,0,"LAS REBAJAS NO TERMINAN NUNCA",0
    db 255
card4:
    db 9,8,"FASE 4",0
    db 12,0,"TELEVISIÓN",0
    db 13,0,"NACIONAL",0
    db 15,0,"LAS NOTICIAS TE ESTÁN MIRANDO",0
    db 255
card5:
    db 9,8,"FASE 5",0
    db 12,0,"TRANSMISOR",0
    db 13,0,"FINAL",0
    db 15,0,"SUBE A LA TORMENTA",0
    db 255
card_common:
    db 18,0,"BUSCA LOS TRES RELÉS",0
    db 255

st_card_upd:
    call tick_timer
    ld de,170
    or a
    sbc hl,de
    ret c
    ld a,ST_PLAY
    jp set_state

; ---------------- JUEGO
st_play_upd:
    ld a,(nmi_flag)
    or a
    jr z,.np
    xor a
    ld (nmi_flag),a
    ld a,(paused)
    xor 1
    ld (paused),a
    call nz,snd_silence
    ld hl,hud_dirty
    set 5,(hl)
.np:
    ld a,(paused)
    or a
    ret nz
    call player_update
    ld a,(game_state)
    cp ST_PLAY
    ret nz
    call camera_update
    call arena_check
    call progress_check
    call ents_update
    call pb_update
    call eb_update
    call boss_update
    ld a,(game_state)
    cp ST_PLAY
    ret nz
    call msg_tick
    ; tiempo de nivel
    ld hl,(level_frames)
    inc hl
    ld (level_frames),hl
    ld a,l
    cp 60
    jr nz,.nt
    ld hl,0
    ld (level_frames),hl
    ld hl,(level_secs)
    inc hl
    ld (level_secs),hl
.nt:
play_draw:
    xor a
    ld (spr_n),a
    call player_draw
    call eb_draw
    call pb_draw
    call boss_draw
    call relay_marks
    call ents_draw
    jp end_sprites

; ---------------- FASE SUPERADA
st_clear_init:
    call snd_stop
    ld a,MUS_CLEAR
    call snd_play
    xor a
    ld (clear_step),a
    ld (pinv),a
    ld (phurt),a
    ld (pshoot),a
    ld (pmoving),a
    ; bonus por tiempo
    ld hl,(level_secs)
    ld de,$0500
    ld bc,180
    call .cmp
    jr c,.b
    ld de,$0300
    ld bc,240
    call .cmp
    jr c,.b
    ld de,$0100
    ld bc,300
    call .cmp
    jr c,.b
    ld de,$0020
.b:
    ld (bonus),de
    jp add_score
.cmp:
    push hl
    or a
    sbc hl,bc
    pop hl
    ret

st_clear_upd:
    call tick_timer
    call ents_update
    ld a,WF_IDLE
    call player_set_frame
    call play_draw
    ld a,(clear_step)
    cp 6
    jr nc,.txt
    ; fila de recuadro
    add a,5
    ld e,a
    ld d,4
    ld b,24
.f:
    ld a,FONT_BASE
    call patch_screen
    inc d
    djnz .f
    ld hl,clear_step
    inc (hl)
    ret
.txt:
    jr nz,.t2
    ld hl,txt_clear
    ld de,msg_buf
    ld bc,20
    ldir
    ld a,(cur_level)
    add a,'0'
    ld (msg_buf+6),a
    ld hl,msg_buf
    ld de,$0706
    call patch_print
    jr .inc
.t2:
    cp 7
    jr nz,.t3
    ld hl,txt_bonus
    ld de,$0608
    call patch_print
    ld hl,bonus_bcd
    ld a,(bonus)
    ld (hl),0
    inc hl
    ld a,(bonus+1)
    ld (hl),a
    inc hl
    ld a,(bonus)
    ld (hl),a
    ld hl,bonus_bcd
    ld de,$1408
    call patch_score
    jr .inc
.t3:
    cp 8
    jr nz,.wait
    ld hl,txt_total
    ld de,$0609
    call patch_print
    ld hl,score
    ld de,$1409
    call patch_score
.inc:
    ld hl,clear_step
    inc (hl)
    ret
.wait:
    ld hl,(state_timer)
    ld de,420
    or a
    sbc hl,de
    ret c
    call update_hiscore
    ld a,(cur_level)
    cp 5
    jr z,.fin
    inc a
    ld (cur_level),a
    call start_level
    ld a,ST_CARD
    jp set_state
.fin:
    ld a,ST_END
    jp set_state

txt_clear: db "¡FASE n SUPERADA!",0,0,0
txt_bonus: db "BONUS TIEMPO",0
txt_total: db "PUNTOS",0

; patch_print: HL = cadena, D = col, E = fila (pantalla, camara fija)
patch_print:
.lp:
    ld a,(hl)
    or a
    ret z
    push hl
    ld l,a
    ld h,0
    ld bc,font_map
    add hl,bc
    ld a,(hl)
    call patch_screen
    pop hl
    inc hl
    inc d
    jr .lp

; patch_score: HL = 3 bytes BCD (puntos/10), D = col, E = fila
patch_score:
    push de
    ld de,txt_buf
    ld a,(hl)
    and $0F
    add a,'0'
    ld (de),a
    inc de
    inc hl
    ld b,2
.lp:
    ld a,(hl)
    rrca
    rrca
    rrca
    rrca
    and $0F
    add a,'0'
    ld (de),a
    inc de
    ld a,(hl)
    and $0F
    add a,'0'
    ld (de),a
    inc de
    inc hl
    djnz .lp
    ld a,'0'
    ld (de),a
    inc de
    xor a
    ld (de),a
    pop de
    ld hl,txt_buf
    jr patch_print

; ---------------- GAME OVER
st_over_init:
    call snd_stop
    call text_screen
    ld hl,over_lines
    call print_lines
    ld de,$0C0A
    call nt_addr
    call vram_wr
    ld hl,txt_points
    call print_cont
    ld hl,score
    call print_score
    call update_hiscore
    ld a,MUS_GAMEOVER
    call snd_play
    jp display_on

over_lines:
    db 9,8,"GAME OVER",0
    db 255
txt_points: db "PUNTOS ",0
txt_cont:   db "¿CONTINUAR?  ",0
txt_left:   db "CONTINUACIONES: ",0

st_over_upd:
    call tick_timer
    ld de,240
    or a
    sbc hl,de
    ret c
    ld a,(continues)
    or a
    jr nz,.ask
    ld hl,(state_timer)
    ld de,300
    or a
    sbc hl,de
    ret c
    ld a,ST_TITLE
    jp set_state
.ask:
    ; cuenta atras de 9 a 0 (un numero por segundo)
    ld hl,(state_timer)
    ld de,240
    or a
    sbc hl,de
    ; hl = frames desde la pregunta
    ld de,600
    push hl
    or a
    sbc hl,de
    pop hl
    jr c,.c
    ld a,ST_TITLE
    jp set_state
.c:
    ; numero = 9 - hl/60
    ld c,9
.dv:
    ld de,60
    or a
    sbc hl,de
    jr c,.dd
    dec c
    jr .dv
.dd:
    add hl,de
    ld a,h
    or l
    jr nz,.nopr
    ld a,c
    ld (tmp1),a
    ld de,$0F09
    call nt_addr
    call vram_wr
    ld hl,txt_cont
    call print_cont
    ld a,(tmp1)
    add a,'0'
    call print_char
    ld de,$1108
    call nt_addr
    call vram_wr
    ld hl,txt_left
    call print_cont
    ld a,(continues)
    add a,'0'
    call print_char
.nopr:
    ld a,(joy_new)
    bit J_B1,a
    ret z
    ld hl,continues
    dec (hl)
    xor a
    ld (score),a
    ld (score+1),a
    ld (score+2),a
    ld a,3
    ld (lives),a
    ld a,ST_PLAY
    jp set_state

; ---------------- FINAL DEL JUEGO
; 0 amanecer de 1998 | 1 casa, tele apagada | 2 tele: 1997 | 3 Wong anime | 4 creditos
st_end_init:
    call update_hiscore
    call snd_stop
    xor a
    ld (final_step),a
    call end_scene
    ld a,MUS_ENDING
    jp snd_play

; show_scene: A = banco, HL = tiles, BC = n tiles, DE = mapa (32x18), IX = paleta
show_scene:
    ld (sc_map),de
    ld (sc_n),bc
    push hl
    push af
    call display_off
    xor a
    ld (vbl_mode),a
    ld b,9
    call vdp_reg            ; sin desplazamiento vertical
    ld a,$26
    ld b,0
    call vdp_reg
    pop af
    ld ($FFFF),a
    pop hl
    ; hasta 176 tiles debajo de la fuente; el resto, en la zona de sprites
    ld bc,(sc_n)
    ld a,b
    or a
    jr nz,.big
    ld a,c
    cp 177
    jr nc,.big
    call tiles_to_bytes
    ld de,0
    call load_vram
    jr .font
.big:
    ld de,0
    ld bc,176*32
    call load_vram          ; HL queda en el tile 176
    ld bc,(sc_n)
    ld a,c
    sub 176
    ld c,a
    ld a,b
    sbc a,0
    ld b,a
    call tiles_to_bytes
    ld de,VRAM_SPR
    call load_vram
.font:
    ld hl,font_game
    ld de,FONT_BASE*32
    ld bc,FONT_COUNT*32
    call load_vram
    ld a,FONT_BASE
    call clear_nt
    ld hl,(sc_map)
    ld de,VRAM_NT
    ld bc,18*64
    call load_vram
    push ix
    pop hl
    call pal_bg_to_buf
    ld hl,pal_spr
    call pal_spr_to_buf
    call upload_pal
    ld hl,0
    ld (font_ofs),hl
    xor a
    ld (text_attr),a
    call hide_sprites
    jp upload_sat

tiles_to_bytes:         ; BC = BC * 32 (conserva HL)
    push hl
    ld h,b
    ld l,c
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld b,h
    ld c,l
    pop hl
    ret

end_scene:
    ld a,(final_step)
    or a
    jr nz,.s1
    ld a,9
    ld hl,end_sun_tiles
    ld bc,END_SUN_NT
    ld de,end_sun_map
    ld ix,pal_sun
    call show_scene
    ld hl,end_l0
    jr .txt
.s1:
    cp 1
    jr nz,.s2
    ld a,COMMON_BANK
    ld hl,end_home_tiles
    ld bc,END_HOME_NT
    ld de,end_home_map0
    ld ix,pal_home
    call show_scene
    ld hl,end_l1
    jr .txt
.s2:
    cp 2
    jr nz,.s3
    ld a,COMMON_BANK
    ld hl,end_home_tiles
    ld bc,END_HOME_NT
    ld de,end_home_map1
    ld ix,pal_home
    call show_scene
    ld a,SFX_CH3
    call sfx_play
    ld hl,end_l2
    jr .txt
.s3:
    cp 3
    jr nz,.s4
    ld a,10
    ld hl,end_anime_tiles
    ld bc,END_ANIME_NT
    ld de,end_anime_map
    ld ix,pal_anime
    call show_scene
    ld a,SFX_ALARM
    call sfx_play
    ld hl,end_l3
    jr .txt
.s4:
    call text_screen
    ld hl,end_l4
    call print_lines
    ld de,$1209
    call nt_addr
    call vram_wr
    ld hl,txt_points
    call print_cont
    ld hl,score
    call print_score
    jp display_on
.txt:
    call print_lines
    jp display_on

end_l0:
    db 19,8,"1 DE ENERO DE 1998",0
    db 21,0,"HONG KONG ENTRA, POR FIN,",0
    db 22,0,"EN EL AÑO QUE LE TOCA.",0
    db 255
end_l1:
    db 19,0,"WONG VUELVE A CASA, AGOTADO.",0
    db 21,0,"ENCIENDE LA TELEVISIÓN...",0
    db 255
end_l2:
    db 19,0,"...Y LA TELE DICE:",0
    db 21,8,"1 DE ENERO DE 1997",0
    db 255
end_l3:
    db 20,8,"¡¿OTRA VEZ 1997?!",0
    db 255
end_l4:
    db 4,8,"FIN... ¿O NO?",0
    db 8,0,"HONG KONG 98",0
    db 9,0,"EL AÑO QUE NO EXISTIÓ",0
    db 13,0,"HISTORIA, GUION Y DIRECCIÓN",0
    db 14,0,"TONY C. WARE",0
    db 16,0,"© 2026 TONY C. WARE  V1.0",0
    db 21,8,"GRACIAS POR JUGAR",0
    db 255

end_times: dw 420,260,220,330,1500

st_end_upd:
    call tick_timer
    ld a,(final_step)
    ; efectos: fuegos artificiales que cambian de color / temblor del susto
    or a
    call z,end_fireworks
    ld a,(final_step)
    cp 3
    call z,end_shake
    ; tiempo de la escena
    ld a,(final_step)
    add a,a
    ld l,a
    ld h,0
    ld de,end_times
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld hl,(state_timer)
    or a
    sbc hl,de
    jr nc,.next
    ; en los creditos, un boton vuelve al titulo
    ld a,(final_step)
    cp 4
    ret nz
    ld hl,(state_timer)
    ld de,120
    or a
    sbc hl,de
    ret c
    ld a,(joy_new)
    and (1<<J_B1)|(1<<J_B2)
    ret z
.next:
    ld a,(final_step)
    cp 4
    jr z,.title
    inc a
    ld (final_step),a
    ld hl,0
    ld (state_timer),hl
    jp end_scene
.title:
    ld a,ST_TITLE
    jp set_state

end_fireworks:
    ld a,(frame_lo)
    and 7
    ret nz
    ld a,(frame_lo)
    rrca
    rrca
    rrca
    and 3
    ld b,a
    ; colores 8, 9 y 15 de la paleta del amanecer rotan entre 6 tonos (el 1998 queda dorado)
    ld hl,end_fw_slots
    ld c,3
.lp:
    push bc
    ld a,(hl)
    inc hl
    push hl
    ld e,a
    ld d,0
    ld a,b
    add a,c
    cp 6
    jr c,.ok
    sub 6
.ok:
    ld l,a
    ld h,0
    push de
    ld de,fw_colors
    add hl,de
    ld a,(hl)
    pop de
    ld hl,pal_buf
    add hl,de
    ld (hl),a
    pop hl
    pop bc
    dec c
    jr nz,.lp
    ld a,1
    ld (pal_dirty),a
    ret

end_fw_slots: db 8,9,15

end_shake:
    ld hl,(state_timer)
    ld a,h
    or a
    jr nz,.off
    ld a,l
    cp 70
    jr nc,.off
    and 2
    ld b,9
    jp vdp_reg
.off:
    xor a
    ld b,9
    jp vdp_reg

; ------------------------------------------------------------------ modulos
    include "lib.asm"
    include "sound.asm"
    include "hud.asm"
    include "play.asm"
    include "ents.asm"
    include "boss.asm"

; ------------------------------------------------------------------ datos fijos
    include "../build/gen/pal.inc"
    include "../build/gen/ending.inc"
    include "../build/gen/fontmap.inc"
    include "../build/gen/music.inc"
font_game:
    incbin "../build/gen/font_game.bin"
sprites_bin:
    incbin "../build/gen/sprites.bin"
end_of_fixed:
    assert end_of_fixed < $7FF0

; ------------------------------------------------------------------ cabecera SEGA
    org $7FF0
    db "TMR SEGA",0,0
    dw 0                ; suma de control (la calcula tools/fix_header.py)
    db $98,$19,$00      ; codigo de producto 1998, version 0
    db $4C              ; region SMS export, tamano declarado 32 KB

; ------------------------------------------------------------------ banco 2: titulo
    bankorg 2,$8000
    include "../build/gen/title.inc"
title_tiles:
    incbin "../build/gen/title_tiles.bin"
title_map:
    incbin "../build/gen/title_map.bin"
title_font:
    incbin "../build/gen/title_font.bin"
end_bank2:
    assert end_bank2 <= $C000

; ------------------------------------------------------------------ banco 3: comun (Wong y final)
    bankorg 3,$8000
wong_bin:
    incbin "../build/gen/wong.bin"
end_home_tiles:
    incbin "../build/gen/end_home_tiles.bin"
end_home_map0:
    incbin "../build/gen/end_home_map0.bin"
end_home_map1:
    incbin "../build/gen/end_home_map1.bin"
end_bank3:
    assert end_bank3 <= $C000

; ------------------------------------------------------------------ bancos 4-8: fases 1-5
    bankorg 4,$8000
    incbin "../build/gen/level1.bin"
    bankorg 5,$8000
    incbin "../build/gen/level2.bin"
    bankorg 6,$8000
    incbin "../build/gen/level3.bin"
    bankorg 7,$8000
    incbin "../build/gen/level4.bin"
    bankorg 8,$8000
    incbin "../build/gen/level5.bin"

; ------------------------------------------------------------------ bancos 9-10: escenas del final
    bankorg 9,$8000
end_sun_tiles:
    incbin "../build/gen/end_sun_tiles.bin"
end_sun_map:
    incbin "../build/gen/end_sun_map.bin"
    bankorg 10,$8000
end_anime_tiles:
    incbin "../build/gen/end_anime_tiles.bin"
end_anime_map:
    incbin "../build/gen/end_anime_map.bin"
