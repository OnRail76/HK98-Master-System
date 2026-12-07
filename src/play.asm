; play.asm - nivel, camara, colisiones, jugador y canales

CAM_MAX     equ (LV1_W-32)*8
GROUND_Y    equ 16+18*8          ; y de los pies sobre la calle (160)

; ================================================================== inicio de partida / reaparicion
play_init:
    call display_off
    xor a
    ld (vbl_mode),a
    ld (paused),a
    call snd_stop
    call page_level
    ld a,$66
    ld b,0
    call vdp_reg
    ld hl,(LV_NTILES)
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld b,h
    ld c,l
    ld hl,bgtiles
    ld de,0
    call load_vram
    ld hl,font_game
    ld de,FONT_BASE*32
    ld bc,FONT_COUNT*32
    call load_vram
    ld hl,sprites_bin
    ld de,VRAM_SPR+SPR_STATIC_FIRST*32
    ld bc,SPR_STATIC_COUNT*32
    call load_vram
    ld hl,0
    ld (font_ofs),hl
    xor a
    ld (text_attr),a
    ld hl,pal_spr
    call pal_spr_to_buf
    ld a,1
    ld (channel),a
    call set_channel_pal
    call upload_pal
    ; vida
    ld a,(hp_max)
    ld (hp),a
    call reset_objects
    call place_player
    call camera_snap
    call draw_full_screen
    call hint_reset
    call level_msg
    ld (msg_ptr),hl
    ld hl,0
    ld (msg_timer),hl
    call hud_draw_all
    call hide_sprites
    call upload_sat
    xor a
    ld (col_pending),a
    ld (patch_n),a
    ld hl,0
    ld (wong_upload),hl
    ld a,$FF
    ld (pframe_up),a
    ld a,(arena_lock)
    or a
    jr nz,.nm
    call level_music
    call snd_play
.nm:
    ld a,(scroll_x)
    ld b,8
    call vdp_reg
    ld a,1
    ld (vbl_mode),a
    jp display_on

; page_level: pagina el banco de la fase actual en el slot 2
page_level:
    ld a,(cur_level)
    add a,3
    ld (cur_bank),a
    ld ($FFFF),a
    ret

; level_msg: HL = mensaje por defecto de la fase
level_msg:
    ld a,(cur_level)
    dec a
    add a,a
    ld l,a
    ld h,0
    ld de,level_msgs
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ret

level_music:
    ld a,(cur_level)
    ld l,a
    ld h,0
    ld de,level_songs-1
    add hl,de
    ld a,(hl)
    ret

level_msgs: dw lm1,lm2,lm3,lm4,lm5
lm1: db "F1  CALLE DE LOS MIL ANUNCIOS",0
lm2: db "F2  METRO DE LOS DESAPARECIDOS",0
lm3: db "F3  GRAN CENTRO COMERCIAL",0
lm4: db "F4  TELEVISIÓN NACIONAL",0
lm5: db "F5  TRANSMISOR FINAL",0
level_songs: db MUS_STAGE1,MUS_STAGE2,MUS_STAGE3,MUS_STAGE4,MUS_STAGE5

; reset_objects: vacia entidades, balas, estados de aparicion y jefe
reset_objects:
    ld hl,pb_base
    ld de,pb_base+1
    ld bc,spawn_state+64-pb_base-1
    ld (hl),0
    ldir
    ld hl,boss_state
    ld de,boss_state+1
    ld bc,arm_base+2*ARM_SZ-boss_state-1
    ld (hl),0
    ldir
    xor a
    ld (arena_lock),a
    ld (ch_cooldown),a
    ret

place_player:
    ld a,(checkpoint)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld (px),hl
    ld h,GROUND_Y-24
    ld l,0
    ld (py),hl
    ld hl,0
    ld (pvy),hl
    ld a,1
    ld (pground),a
    xor a
    ld (pdir),a
    ld (phurt),a
    ld (pdead),a
    ld (pshoot),a
    ld (pshootup),a
    ld (pcrouch),a
    ld a,90
    ld (pinv),a
    ret

; set_channel_pal: copia la paleta del canal actual a pal_buf
set_channel_pal:
    ld a,(channel)
    ld hl,LV_PALS
    dec a
    jr z,.s
    ld hl,LV_PALS+16
    dec a
    jr z,.s
    ld hl,LV_PALS+32
.s:
    jp pal_bg_to_buf

; ================================================================== camara
camera_snap:
    ld hl,(px)
    ld de,96
    or a
    sbc hl,de
    jr nc,.p
    ld hl,0
.p:
    ld de,CAM_MAX
    push hl
    or a
    sbc hl,de
    pop hl
    jr c,.ok
    ld hl,CAM_MAX
.ok:
    ld (camx),hl
    call cam_col
    ld (last_lcol),a
    jp set_scroll

; cam_col: A = camx >> 3
cam_col:
    ld hl,(camx)
    ld a,l
    srl h
    rra
    srl h
    rra
    srl h
    rra
    ret

set_scroll:
    ld a,(camx)
    neg
    ld (scroll_x),a
    ret

camera_update:
    ld a,(arena_lock)
    or a
    ret nz
    ; al entrar en la arena, la camara avanza sola hasta el final
    ld hl,(px)
    ld de,ARENA_COL*8+24
    or a
    sbc hl,de
    jr c,.follow
    ld hl,(camx)
    inc hl
    inc hl
    jr .set
.follow:
    ; objetivo: mantener a Wong entre 96 y 136 pixeles de pantalla
    ld hl,(px)
    ld de,(camx)
    or a
    sbc hl,de           ; hl = x pantalla de Wong
    ld a,h
    or a
    jr nz,.right        ; (no deberia pasar)
    ld a,l
    cp 136
    jr nc,.right
    cp 96
    jr c,.left
    jr .done
.right:
    ld hl,(px)
    ld de,136
    or a
    sbc hl,de
    jr .set
.left:
    ld hl,(px)
    ld de,96
    or a
    sbc hl,de
    jr nc,.set
    ld hl,0
.set:
    ; limitar a [0, CAM_MAX] y a 4 px por frame
    bit 7,h
    jr z,.np
    ld hl,0
.np:
    ld de,CAM_MAX
    push hl
    or a
    sbc hl,de
    pop hl
    jr c,.lim
    ld hl,CAM_MAX
.lim:
    ld (camx),hl
.done:
    call set_scroll
    ; columnas
    call cam_col
    ld b,a
    ld a,(last_lcol)
    cp b
    ret z
    ld a,b
    ld (last_lcol),a
    jr c,.moved_right   ; last < nuevo
    ; a la izquierda: dibujar nuevo+1
    inc a
    jp fill_col
.moved_right:
    add a,32
    jp fill_col

; comprobar bloqueo de arena
arena_check:
    ld a,(arena_lock)
    or a
    ret nz
    ld hl,(camx)
    ld de,CAM_MAX
    or a
    sbc hl,de
    ret c
    ld hl,(px)
    ld de,ARENA_COL*8+24
    or a
    sbc hl,de
    ret c
    ld a,1
    ld (arena_lock),a
    jp boss_start

; ================================================================== dibujo de columnas
; fill_col: A = columna del mundo -> col_buf y col_pending
fill_col:
    push iy
    ld c,a
    and 31
    inc a
    ld (col_pending),a
    ld l,c
    ld h,0
    add hl,hl
    ld de,lv1_coladdr
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld iy,col_buf
    ld b,22
.lp:
    ld a,(de)
    inc de
    ld l,a
    ld h,blk_cls>>8
    ld a,(hl)
    cp C_RELAY
    jr z,.relay
    cp C_GATE
    jr z,.gate
.norm:
    ld h,blk_tile>>8
    ld a,(hl)
.st:
    ld (iy+0),a
    inc iy
    djnz .lp
    pop iy
    ret
.relay:
    ld h,blk_aux>>8
    ld a,(hl)
    inc a
    ld c,a
    ld a,(relay_flags)
.rs:
    rrca
    dec c
    jr nz,.rs
    jr nc,.norm
.alt:
    ld h,blk_alt>>8
    ld a,(hl)
    jr .st
.gate:
    ld a,(gate_open)
    or a
    jr z,.norm
    jr .alt

; draw_col_vram: escribe col_buf en la columna (col_pending-1) de la nametable (VBlank)
draw_col_vram:
    ld a,(col_pending)
    dec a
    add a,a
    ld l,a
    ld h,0
    ld de,VRAM_NT+2*32*2
    add hl,de
    ld de,64
    ld ix,col_buf
    ld b,22
.lp:
    ld a,l
    out (VDP_CTRL),a
    ld a,h
    or $40
    out (VDP_CTRL),a
    ld a,(ix+0)
    out (VDP_DATA),a
    xor a
    out (VDP_DATA),a
    inc ix
    add hl,de
    djnz .lp
    xor a
    ld (col_pending),a
    ret

draw_full_screen:
    call cam_col
    inc a
    ld b,32
.lp:
    push bc
    push af
    call fill_col
    call draw_col_vram
    pop af
    pop bc
    inc a
    djnz .lp
    ret

; patch_cell: D = columna del mundo, E = fila (0..21), A = tile -> cola de parches si es visible
patch_cell:
    push bc
    push hl
    ld c,a
    ld a,(patch_n)
    cp 32
    jr nc,.x
    ; visible si columna-L esta en 1..32
    push de
    call cam_col
    pop de
    ld b,a
    ld a,d
    sub b
    jr z,.x
    cp 33
    jr nc,.x
    ; direccion = NT + ((fila+2)*32 + (col&31))*2
    push de
    ld a,e
    add a,2
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,d
    and 31
    or l
    ld l,a
    add hl,hl
    ld de,VRAM_NT
    add hl,de
    ex de,hl
    ld a,(patch_n)
    ld l,a
    add a,a
    add a,l
    ld l,a
    ld h,0
    push bc
    ld bc,patch_q
    add hl,bc
    pop bc
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    ld (hl),c
    ld hl,patch_n
    inc (hl)
    pop de
.x:
    pop hl
    pop bc
    ret

do_patches:
    ld hl,patch_q
    ld b,a
.lp:
    ld a,(hl)
    out (VDP_CTRL),a
    inc hl
    ld a,(hl)
    or $40
    out (VDP_CTRL),a
    inc hl
    ld a,(hl)
    out (VDP_DATA),a
    inc hl
    xor a
    out (VDP_DATA),a
    djnz .lp
    ld (patch_n),a
    ret

; patch_nt: patch directo de pantalla (camara bloqueada): D = col pantalla, E = fila pantalla, A = tile
patch_screen:
    push bc
    push hl
    ld c,a
    ld a,(patch_n)
    cp 32
    jr nc,.x
    push de
    ld l,e
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,d
    or l
    ld l,a
    add hl,hl
    ld de,VRAM_NT
    add hl,de
    ex de,hl
    ld a,(patch_n)
    ld l,a
    add a,a
    add a,l
    ld l,a
    ld h,0
    push bc
    ld bc,patch_q
    add hl,bc
    pop bc
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    ld (hl),c
    ld hl,patch_n
    inc (hl)
    pop de
.x:
    pop hl
    pop bc
    ret

; ================================================================== colisiones con el mapa
; get_cls: HL = x del mundo, A = y de pantalla -> A = clase efectiva. Conserva BC, DE, HL.
; Guarda el bloque en last_blk.
get_cls:
    push bc
    push de
    push hl
    sub 16
    jr c,.empty
    cp 22*8
    jr nc,.solid
    rrca
    rrca
    rrca
    and $1F
    ld e,a
    ld a,h
    cp LV1_W/32
    jr nc,.solid
    ld a,l
    srl h
    rra
    srl h
    rra
    srl h
    rra
    ld l,a
    ld h,0
    add hl,hl
    ld bc,lv1_coladdr
    add hl,bc
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ld d,0
    add hl,de
    ld l,(hl)
    ld a,l
    ld (last_blk),a
    ld h,blk_cls>>8
    ld a,(hl)
    cp C_CH2
    jr z,.ch2
    cp C_CH3
    jr z,.ch3
    cp C_GATE
    jr z,.gate
.ret:
    pop hl
    pop de
    pop bc
    ret
.ch2:
    ld a,(channel)
    cp 2
    ld a,C_ONEWAY
    jr z,.ret
.empty:
    xor a
    jr .ret
.ch3:
    ld a,(channel)
    cp 3
    jr z,.empty
.solid:
    ld a,C_SOLID
    jr .ret
.gate:
    ld a,(gate_open)
    or a
    jr z,.solid
    jr .empty

; is_solid: Z si la clase A es solida (1 u 8)
is_solid:
    cp C_SOLID
    ret z
    cp C_HAZSOLID
    ret

; probe2: comprueba (px+4, A) y (px+11, A). Devuelve A = 1 si hay solido, 2 si solo plataforma,
; 8 si suelo peligroso, 0 nada.
probe_ground:
    ld c,a
    ld hl,(px)
    ld de,4
    add hl,de
    ld a,c
    call get_cls
    ld b,a
    ld de,7
    add hl,de
    ld a,c
    call get_cls
    ; combinar b y a
    cp C_SOLID
    ret z
    ld e,a
    ld a,b
    cp C_SOLID
    ret z
    cp C_HAZSOLID
    ret z
    ld a,e
    cp C_HAZSOLID
    ret z
    cp C_ONEWAY
    ret z
    ld a,b
    cp C_ONEWAY
    ret z
    xor a
    ret

probe_solid2:       ; A = y; devuelve Z si hay solido en px+4 o px+11
    ld c,a
    ld hl,(px)
    ld de,4
    add hl,de
    ld a,c
    call get_cls
    call is_solid
    ret z
    ld de,7
    add hl,de
    ld a,c
    call get_cls
    jp is_solid

; ================================================================== jugador
player_update:
    ld a,(pdead)
    or a
    jp nz,player_dying
    ld hl,pinv
    call dec_nz
    ld hl,pshoot
    call dec_nz
    ld hl,pshootup
    call dec_nz
    ld hl,ch_cooldown
    call dec_nz
    ld hl,pauto
    call dec_nz
    ld hl,gate_msg_t
    call dec_nz
    xor a
    ld (pmoving),a
    ld a,(phurt)
    or a
    jr z,.control
    dec a
    ld (phurt),a
    ld a,(pdir)
    or a
    ld a,-1
    jr z,.kb
    ld a,1
.kb:
    ld b,1
    call move_x
    jp .vertical
.control:
    xor a
    ld (pcrouch),a
    ld a,(joy)
    bit J_DOWN,a
    jr z,.nocr
    ld a,(pground)
    or a
    jr z,.nocr
    ld a,1
    ld (pcrouch),a
    jr .nomove
.nocr:
    ld a,(frame_lo)
    and 1
    inc a
    ld b,a
    ld a,(joy)
    bit J_LEFT,a
    jr z,.nl
    ld a,1
    ld (pdir),a
    ld (pmoving),a
    ld a,-1
    call move_x
    jr .nomove
.nl:
    ld a,(joy)
    bit J_RIGHT,a
    jr z,.nomove
    xor a
    ld (pdir),a
    inc a
    ld (pmoving),a
    ld a,1
    call move_x
.nomove:
    ; cambio de canal: abajo + 1 + 2
    ld a,(joy)
    and (1<<J_DOWN)|(1<<J_B1)|(1<<J_B2)
    cp (1<<J_DOWN)|(1<<J_B1)|(1<<J_B2)
    jr nz,.nosw
    ld a,(joy_new)
    and (1<<J_B1)|(1<<J_B2)
    jr z,.nosw
    ld a,(ch_cooldown)
    or a
    jr nz,.nosw
    call switch_channel
    jp .vertical
.nosw:
    ; salto
    ld a,(joy_new)
    bit J_B2,a
    jr z,.nojump
    ld a,(joy)
    bit J_DOWN,a
    jr nz,.nojump
    ld a,(pground)
    or a
    jr z,.nojump
    ld hl,-$480
    ld (pvy),hl
    xor a
    ld (pground),a
    ld a,SFX_JUMP
    call sfx_play
.nojump:
    ; disparo
    ld a,(joy_new)
    bit J_B1,a
    jr nz,.fire
    ld a,(joy)
    bit J_B1,a
    jr z,.nofire
    ld a,(pauto)
    or a
    jr nz,.nofire
.fire:
    ld a,(joy)
    and (1<<J_DOWN)|(1<<J_B2)
    cp (1<<J_DOWN)|(1<<J_B2)
    jr z,.nofire        ; parte de la combinacion de canal
    call player_fire
.nofire:
    ; interactuar
    ld a,(joy_new)
    bit J_UP,a
    call nz,player_interact
.vertical:
    ld a,(pground)
    or a
    jr z,.air
    ; en el suelo: comprobar apoyo
    ld a,(py+1)
    add a,24
    call probe_ground
    cp C_HAZSOLID
    call z,player_hurt
    ld a,(pground)
    or a
    jp z,.air           ; el dano puede haber lanzado a Wong
    ld a,(py+1)
    add a,24
    call probe_ground
    or a
    jp nz,.vdone
    xor a
    ld (pground),a
    ld hl,0
    ld (pvy),hl
.air:
    ld hl,(pvy)
    ld de,$60
    bit 7,h
    jr z,.g
    ld a,(phurt)
    or a
    jr nz,.g
    ld a,(joy)
    bit J_B2,a
    jr z,.g
    ld de,$30
.g:
    add hl,de
    bit 7,h
    jr nz,.gst
    ld a,h
    cp 4
    jr c,.gst
    ld hl,$400
.gst:
    ld (pvy),hl
    ld de,(py)
    add hl,de           ; nueva y (8.8)
    ld a,(pvy+1)
    bit 7,a
    jr nz,.up
    ; cayendo: sondear pies
    push hl
    ld a,h
    add a,23
    ld (probe_y),a
    call probe_ground
    pop hl
    or a
    jr z,.nofloor
    ld b,a
    ld a,(probe_y)
    sub 16
    and $F8
    add a,16
    ld c,a              ; techo del tile
    ld a,b
    cp C_ONEWAY
    jr nz,.land
    ld a,(py+1)
    add a,24
    dec a
    cp c
    jr nc,.nofloor      ; ya estaba por debajo de la plataforma
.land:
    ld a,c
    sub 24
    ld h,a
    ld l,0
    ld (py),hl
    ld hl,0
    ld (pvy),hl
    ld a,1
    ld (pground),a
    ld a,b
    cp C_HAZSOLID
    call z,player_hurt
    jr .vdone
.nofloor:
    ; caer fuera de pantalla -> muerte
    ld a,h
    cp 192
    jr c,.stv
    cp 230
    jr nc,.stv
    ld (py),hl
    jp player_kill
.stv:
    ld (py),hl
    jr .vdone
.up:
    ; subiendo: sondear cabeza
    ld a,h
    cp 4
    jr c,.bump
    push hl
    add a,2
    call probe_solid2
    pop hl
    jr z,.bump
    ld (py),hl
    jr .vdone
.bump:
    ld hl,0
    ld (pvy),hl
.vdone:
    call player_hazard_touch
    jp player_anim

dec_nz:
    ld a,(hl)
    or a
    ret z
    dec (hl)
    ret

; move_x: A = direccion (+1/-1), B = pasos
move_x:
    ld (mv_dir),a
.lp:
    push bc
    ld hl,(px)
    ld a,(mv_dir)
    bit 7,a
    jr nz,.l
    inc hl
    ld de,13
    jr .chk
.l:
    dec hl
    ld de,2
.chk:
    ld (mv_new),hl
    add hl,de
    ld a,(pcrouch)
    or a
    ld a,(py+1)
    jr nz,.cr
    add a,3
    call get_cls
    call is_solid
    jr z,.stop
    ld a,(py+1)
.cr:
    add a,12
    call get_cls
    call is_solid
    jr z,.stop
    ld a,(py+1)
    add a,21
    call get_cls
    call is_solid
    jr z,.stop
    ; limites de pantalla
    ld hl,(mv_new)
    ld de,(camx)
    or a
    sbc hl,de
    jr c,.stop
    ld a,h
    or a
    jr nz,.stop
    ld a,l
    cp 4
    jr c,.stop
    cp 241
    jr nc,.stop
    ld hl,(mv_new)
    ld (px),hl
    pop bc
    djnz .lp
    ret
.stop:
    pop bc
    ; ¿es la puerta del transmisor?
    ld a,(last_blk)
    ld l,a
    ld h,blk_cls>>8
    ld a,(hl)
    cp C_GATE
    ret nz
    ld a,(gate_open)
    or a
    ret nz
    ld a,(gate_msg_t)
    or a
    ret nz
    ld a,250
    ld (gate_msg_t),a
    ld a,SFX_DENY
    call sfx_play
    ; "FALTAN n RELÉS" / "FALTA 1 RELÉ"
    ld a,(relay_count)
    ld b,a
    ld a,3
    sub b
    push af
    cp 1
    ld hl,txt_falta1
    jr z,.cp
    ld hl,txt_faltan
.cp:
    ld de,msg_buf
    ld bc,24
    ldir
    pop af
    cp 1
    jr z,.sh
    add a,'0'
    ld (msg_buf+7),a
.sh:
    ld hl,msg_buf
    jp show_msg

txt_faltan: db "FALTAN n RELÉS",0,0,0,0,0,0,0,0,0
txt_falta1: db "FALTA 1 RELÉ",0,0,0,0,0,0,0,0,0,0,0

player_hazard_touch:
    ; charcos electrificados tocados con las piernas (clase 5 no se usa: comprobar pies)
    ret

; ------------------------------------------------------------------ disparo
player_fire:
    ld a,12
    ld (pauto),a
    ld hl,pb_base
    ld b,PB_N
.f:
    ld a,(hl)
    or a
    jr z,.got
    ld de,PB_SZ
    add hl,de
    djnz .f
    ret
.got:
    ld (hl),1
    inc hl
    push hl
    ld a,SFX_SHOOT
    call sfx_play
    ld a,8
    ld (pshoot),a
    ld a,(joy)
    bit J_UP,a
    jr z,.horiz
    ld a,(pcrouch)
    or a
    jr nz,.horiz
    ; hacia arriba
    ld a,10
    ld (pshootup),a
    ld hl,(px)
    ld de,10
    ld a,(pdir)
    or a
    jr z,.ux
    ld de,-2
.ux:
    add hl,de
    ex de,hl
    pop hl
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    ld a,(py+1)
    sub 6
    ld (hl),a
    inc hl
    ld (hl),0
    inc hl
    ld (hl),-6
    ret
.horiz:
    ld a,(pdir)
    or a
    ld hl,(px)
    ld de,12
    ld c,6
    jr z,.hx
    ld de,-4
    ld c,-6
.hx:
    add hl,de
    ex de,hl
    pop hl
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    ld a,(pcrouch)
    or a
    ld a,(py+1)
    jr z,.ny
    add a,6
.ny:
    add a,9
    ld (hl),a
    inc hl
    ld (hl),c
    inc hl
    ld (hl),0
    ret

; ------------------------------------------------------------------ interactuar (reles)
player_interact:
    ld hl,(px)
    ld de,3
    add hl,de
    ld b,3
.px:
    ld a,(py+1)
    add a,16
    call get_cls
    cp C_RELAY
    jr z,.relay
    ld a,(py+1)
    add a,8
    call get_cls
    cp C_RELAY
    jr z,.relay
    ld de,5
    add hl,de
    djnz .px
    ret
.relay:
    ld a,(last_blk)
    ld l,a
    ld h,blk_aux>>8
    ld a,(hl)           ; indice del rele
    ld c,a
    inc a
    ld b,a
    ld a,(relay_flags)
.rs:
    rrca
    djnz .rs
    ret c               ; ya activado
    ; activar
    ld b,c
    inc b
    ld a,%10000000
.ms:
    rlca
    djnz .ms
    ld hl,relay_flags
    or (hl)
    ld (hl),a
    ld hl,relay_count
    inc (hl)
    ld de,$0100         ; 1000 puntos
    call add_score
    ld hl,hud_dirty
    set 3,(hl)
    ld a,SFX_RELAY
    call sfx_play
    ; parchear los 4 tiles del rele
    ld l,c
    ld h,0
    add hl,hl
    ld de,lv1_relays
    add hl,de
    ld d,(hl)           ; columna
    inc hl
    ld e,(hl)           ; fila
    call relay_patch
    inc d
    call relay_patch
    inc e
    call relay_patch
    dec d
    call relay_patch
    ld a,(relay_count)
    cp 3
    ld hl,msg_relay
    jr nz,.msg
    ld a,1
    ld (gate_open),a
    call gate_patch
    ld hl,msg_gate
.msg:
    jp show_msg

msg_relay: db "¡RELÉ ACTIVADO!",0
msg_gate:  db "¡RUTA DEL TRANSMISOR ABIERTA!",0

; relay_patch: D = col, E = fila -> parchea con el tile alternativo del bloque
relay_patch:
    push de
    call block_at
    ld h,blk_alt>>8
    ld a,(hl)
    pop de
    jp patch_cell

; block_at: D = col, E = fila -> L = bloque (H destruido)
block_at:
    ld l,d
    ld h,0
    add hl,hl
    push de
    ld de,lv1_coladdr
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    pop de
    ld a,e
    add a,l
    ld l,a
    jr nc,.n
    inc h
.n:
    ld l,(hl)
    ret

gate_patch:
    ; columnas de la puerta: buscar bloques C_GATE en las columnas visibles cercanas a ARENA-5
    ld d,ARENA_COL-5
.c:
    ld e,0
.r:
    push de
    call block_at
    ld h,blk_cls>>8
    ld a,(hl)
    cp C_GATE
    jr nz,.nx
    ld h,blk_alt>>8
    ld a,(hl)
    pop de
    push de
    call patch_cell
.nx:
    pop de
    inc e
    ld a,e
    cp 22
    jr nz,.r
    inc d
    ld a,d
    cp ARENA_COL-3
    jr nz,.c
    ret

; ------------------------------------------------------------------ canales
switch_channel:
    ld a,(channel)
    ld (ch_old),a
    inc a
    cp 4
    jr c,.s
    ld a,1
.s:
    ld (channel),a
    ; comprobar que Wong no queda dentro de un solido
    ld a,(py+1)
    add a,3
    call probe_solid2
    jr z,.deny
    ld a,(py+1)
    add a,12
    call probe_solid2
    jr z,.deny
    ld a,(py+1)
    add a,21
    call probe_solid2
    jr z,.deny
    ; aceptado
    ld a,20
    ld (ch_cooldown),a
    ld a,(pinv)
    cp 30
    jr nc,.inv
    ld a,30
    ld (pinv),a
.inv:
    call set_channel_pal
    ld hl,hud_dirty
    set 2,(hl)
    ld a,(channel)
    add a,SFX_CH1-1
    call sfx_play
    jp ents_channel_changed
.deny:
    ld a,(ch_old)
    ld (channel),a
    ld a,10
    ld (ch_cooldown),a
    ld a,SFX_DENY
    jp sfx_play

; ------------------------------------------------------------------ dano y muerte
player_hurt:
    ld a,(pinv)
    or a
    ret nz
    ld a,(pdead)
    or a
    ret nz
    ld a,(cheat)
    or a
    ret nz
.hit:
    ld hl,hp
    dec (hl)
    ld hl,hud_dirty
    set 1,(hl)
    ld a,SFX_HURT
    call sfx_play
    ld a,90
    ld (pinv),a
    ld a,12
    ld (phurt),a
    ld hl,-$300
    ld (pvy),hl
    xor a
    ld (pground),a
    ld a,(hp)
    or a
    ret nz
player_kill:
    ld a,(pdead)
    or a
    ret nz
    ld a,120
    ld (pdead),a
    xor a
    ld (hp),a
    ld hl,hud_dirty
    set 1,(hl)
    ld hl,-$380
    ld (pvy),hl
    call snd_stop
    ld a,SFX_EXPLODE
    jp sfx_play

player_dying:
    dec a
    ld (pdead),a
    jr z,.over
    ld hl,(pvy)
    ld de,$40
    add hl,de
    ld (pvy),hl
    ld de,(py)
    add hl,de
    ld a,h
    cp 200
    jr nc,.off
    ld (py),hl
.off:
    ld a,WF_HURT
    jp player_set_frame
.over:
    ld hl,lives
    dec (hl)
    jr z,.gameover
    jp play_init
.gameover:
    ld a,ST_OVER
    jp set_state

; ------------------------------------------------------------------ animacion
player_anim:
    ld a,(phurt)
    or a
    ld a,WF_HURT
    jr nz,.set
    ld a,(pground)
    or a
    jr nz,.gr
    ld a,(pshoot)
    or a
    ld a,WF_JSHOOT
    jr nz,.set
    ld a,WF_JUMP
    jr .set
.gr:
    ld a,(pcrouch)
    or a
    jr z,.nc
    ld a,(pshoot)
    or a
    ld a,WF_CSHOOT
    jr nz,.set
    ld a,WF_CROUCH
    jr .set
.nc:
    ld a,(pshootup)
    or a
    ld a,WF_UP
    jr nz,.set
    ld a,(pmoving)
    or a
    jr z,.idle
    ld hl,panim
    inc (hl)
    ld a,(hl)
    rrca
    rrca
    rrca
    and 3
    add a,WF_RUN1
    jr .set
.idle:
    ld a,(pshoot)
    or a
    ld a,WF_SHOOT
    jr nz,.set
    ld a,(frame_lo)
    and 127
    cp 6
    ld a,WF_BLINK
    jr c,.set
    ld a,WF_IDLE
.set:
player_set_frame:
    ld b,a
    ld a,(pdir)
    or a
    ld a,b
    jr z,.r
    add a,WONG_NFRAMES
.r:
    ld (pframe),a
    ld b,a
    ld a,(pframe_up)
    cp b
    ret z
    ld a,b
    ld (pframe_up),a
    ; puntero = wong_bin + frame*192
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl       ; *64
    ld d,h
    ld e,l
    add hl,hl       ; *128
    add hl,de       ; *192
    ld de,wong_bin
    add hl,de
    ld (wong_upload),hl
    ret

upload_wong:
    ld a,COMMON_BANK
    ld ($FFFF),a
    ex de,hl
    ld hl,VRAM_SPR
    call vram_wr
    ex de,hl
    ld bc,192*256+VDP_DATA
    otir
    ld a,(cur_bank)
    ld ($FFFF),a
    ld hl,0
    ld (wong_upload),hl
    ret

player_draw:
    ld a,(pinv)
    and 4
    jr z,.vis
    ld a,(pdead)
    or a
    ret z
.vis:
    ld hl,(px)
    ld de,(camx)
    or a
    sbc hl,de
    ld a,(py+1)
    ld d,a
    ld c,0
    push hl
    push de
    call put16
    pop de
    pop hl
    ld a,d
    add a,16
    ld d,a
    ld c,4
    call put8
    ld de,8
    add hl,de
    ld a,(py+1)
    add a,16
    ld d,a
    ld c,5
    jp put8

; ------------------------------------------------------------------ pistas y puntos de control
hint_reset:
    ld hl,lv1_hints
    xor a
    ld (hint_next),a
    ld a,(checkpoint)
    ld c,a
.lp:
    ld a,(hl)
    cp 255
    ret z
    cp c
    ret nc
    inc hl
    inc hl
    inc hl
    ld a,(hint_next)
    inc a
    ld (hint_next),a
    jr .lp

progress_check:
    ; columna actual de Wong
    ld hl,(px)
    ld de,8
    add hl,de
    ld a,l
    srl h
    rra
    srl h
    rra
    srl h
    rra
    ld c,a
    ; pistas
    ld a,(hint_next)
    ld l,a
    add a,a
    add a,l
    ld l,a
    ld h,0
    ld de,lv1_hints
    add hl,de
    ld a,(hl)
    cp 255
    jr z,.cp
    ld b,a
    ld a,c
    cp b
    jr c,.cp
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld hl,hint_next
    inc (hl)
    ex de,hl
    push bc
    call show_msg
    pop bc
.cp:
    ; puntos de control
    ld hl,lv1_checkpoints
.cl:
    ld a,(hl)
    cp 255
    ret z
    ld b,a
    ld a,c
    cp b
    jr c,.cn
    ld a,(checkpoint)
    cp b
    jr nc,.cn
    ld a,b
    ld (checkpoint),a
.cn:
    inc hl
    jr .cl

; show_msg: HL = cadena para la fila de mensajes durante 4 s
show_msg:
    ld (msg_ptr),hl
    ld hl,240
    ld (msg_timer),hl
    ld hl,hud_dirty
    set 5,(hl)
    ret

msg_tick:
    ld hl,(msg_timer)
    ld a,h
    or l
    ret z
    dec hl
    ld (msg_timer),hl
    ld a,h
    or l
    ret nz
    ld a,(boss_state)
    or a
    jr nz,.boss
    call level_msg
    ld (msg_ptr),hl
    ld hl,hud_dirty
    set 5,(hl)
    ret
.boss:
    ld a,1
    ld (boss_bar_dirty),a
    ret
