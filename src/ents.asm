; ents.asm - enemigos, objetos, balas y aparicion

ET_TV       equ 1
ET_MASCOT   equ 2
ET_GHOST    equ 3
ET_BATTERY  equ 4
ET_PUFF     equ 5
ET_EXPL     equ 6
ET_INSP     equ 7
ET_ROBOT    equ 8
ET_PRES     equ 9
ET_ANT      equ 10

; tablas por tipo (indice 0..6)
hb_x:   db 0, 2, 2, 2, 1, 0, 0, 3, 2, 2, 5
hb_w:   db 0,12,12,12, 6, 0, 0,10,12,12, 6
hb_y:   db 0, 3, 2, 1, 0, 0, 0, 1, 2, 0, 0
hb_h:   db 0,13,14,13, 8, 0, 0,15,14,14,16
ent_hp: db 0, 1, 2, 1, 1, 0, 0, 2, 3, 3, 4
ent_pts: dw 0,$0010,$0020,$0015,$0010,0,0,$0030,$0040,$0040,$0050   ; BCD puntos/10

; is_foe: Z si A es un tipo de enemigo atacable
is_foe:
    cp ET_TV
    ret z
    cp ET_MASCOT
    ret z
    cp ET_GHOST
    ret z
    cp ET_INSP
    ret c
    cp ET_ANT+1
    jr nc,.no
    cp a
    ret
.no:
    or 1
    ret

call_hl:
    jp (hl)

; ------------------------------------------------------------------ caja de solapamiento
; overlap: carry si la caja A y la caja B se solapan
overlap:
    ld hl,(ov_bx)
    ld a,(ov_bw)
    add a,l
    ld l,a
    jr nc,.a
    inc h
.a:
    ld de,(ov_ax)
    or a
    sbc hl,de
    jr c,.no
    jr z,.no
    ld hl,(ov_ax)
    ld a,(ov_aw)
    add a,l
    ld l,a
    jr nc,.b
    inc h
.b:
    ld de,(ov_bx)
    or a
    sbc hl,de
    jr c,.no
    jr z,.no
    ld a,(ov_by)
    ld b,a
    ld a,(ov_bh)
    add a,b
    ld b,a
    ld a,(ov_ay)
    cp b
    jr nc,.no
    ld a,(ov_ay)
    ld b,a
    ld a,(ov_ah)
    add a,b
    ld b,a
    ld a,(ov_by)
    cp b
    jr nc,.no
    scf
    ret
.no:
    or a
    ret

wong_box_a:
    ld hl,(px)
    inc hl
    inc hl
    inc hl
    ld (ov_ax),hl
    ld a,10
    ld (ov_aw),a
    ld a,(pcrouch)
    or a
    ld a,(py+1)
    jr nz,.c
    add a,2
    ld (ov_ay),a
    ld a,22
    ld (ov_ah),a
    ret
.c:
    add a,10
    ld (ov_ay),a
    ld a,14
    ld (ov_ah),a
    ret

; ent_box_b: IX = entidad -> caja B
ent_box_b:
    ld a,(ix+E_TYPE)
    ld e,a
    ld d,0
    ld hl,hb_x
    add hl,de
    ld a,(hl)
    ld l,(ix+E_XL)
    ld h,(ix+E_XH)
    add a,l
    ld l,a
    jr nc,.n
    inc h
.n:
    ld (ov_bx),hl
    ld hl,hb_w
    add hl,de
    ld a,(hl)
    ld (ov_bw),a
    ld hl,hb_y
    add hl,de
    ld a,(hl)
    add a,(ix+E_Y)
    ld (ov_by),a
    ld hl,hb_h
    add hl,de
    ld a,(hl)
    ld (ov_bh),a
    ret

; ------------------------------------------------------------------ movimiento con punto fijo
; ent_move_x: x += vx/16
ent_move_x:
    ld a,(ix+E_VX)
    ld l,a
    ld h,0
    bit 7,a
    jr z,.p
    dec h
.p:
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,h
    rla
    sbc a,a
    ld b,a
    ld a,(ix+E_XF)
    add a,l
    ld (ix+E_XF),a
    ld a,(ix+E_XL)
    adc a,h
    ld (ix+E_XL),a
    ld a,(ix+E_XH)
    adc a,b
    ld (ix+E_XH),a
    ret

ent_move_y:
    ld a,(ix+E_VY)
    ld l,a
    ld h,0
    bit 7,a
    jr z,.p
    dec h
.p:
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,(ix+E_YF)
    add a,l
    ld (ix+E_YF),a
    ld a,(ix+E_Y)
    adc a,h
    ld (ix+E_Y),a
    ret

; ent_hl_x: HL = x de la entidad
ent_x:
    ld l,(ix+E_XL)
    ld h,(ix+E_XH)
    ret

; ent_dx_wong: HL = (px) - x de la entidad (con signo)
ent_dx_wong:
    ld de,(px)
    ld l,(ix+E_XL)
    ld h,(ix+E_XH)
    ex de,hl
    or a
    sbc hl,de
    ret

; abs16: HL = |HL|
abs16:
    bit 7,h
    ret z
    ld a,h
    cpl
    ld h,a
    ld a,l
    cpl
    ld l,a
    inc hl
    ret

; walker_blocked: Z clear (NZ) si delante hay pared o vacio. Usa direccion E_DIR.
walker_blocked:
    call ent_x
    ld a,(ix+E_DIR)
    or a
    jr nz,.l
    ld de,16
    add hl,de
    jr .c
.l:
    dec hl
.c:
    ld a,(ix+E_Y)
    add a,8
    call get_cls
    call is_solid
    jr z,.yes
    ld a,(ix+E_Y)
    add a,16
    call get_cls
    or a
    jr z,.yes
    cp C_RELAY
    jr z,.yes
    cp C_HAZ
    jr z,.yes
    xor a
    ret
.yes:
    or 1
    ret

turn:
    ld a,(ix+E_DIR)
    xor 1
    ld (ix+E_DIR),a
    ld a,(ix+E_VX)
    neg
    ld (ix+E_VX),a
    ret

; ------------------------------------------------------------------ aparicion
chbit:
    ld a,(channel)
    cp 1
    ld a,1
    ret z
    ld a,(channel)
    cp 2
    ld a,2
    ret z
    ld a,4
    ret

spawn_check:
    ld a,(arena_lock)
    or a
    ret nz
    call chbit
    ld (tmp1),a
    ld hl,lv1_spawns
    ld c,0
.lp:
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld a,d
    and e
    inc a
    ret z               ; $FFFF fin
    push hl
    ld hl,(camx)
    ex de,hl
    or a
    sbc hl,de
    ld de,16
    add hl,de
    ld a,h
    or a
    jr z,.in
    dec a
    jr nz,.out
    ld a,l
    cp 32
    jr nc,.out
.in:
    ; estado
    ld b,0
    ld hl,spawn_state
    add hl,bc
    ld a,(hl)
    or a
    jr nz,.out
    pop hl
    push hl
    inc hl
    inc hl
    ld a,(tmp1)
    and (hl)
    jr z,.out
    pop hl
    push hl
    dec hl
    dec hl
    call spawn_ent
.out:
    pop hl
    inc hl
    inc hl
    inc hl
    inc c
    jr .lp

; spawn_ent: HL = entrada (x16, y, tipo, mascara), C = indice
spawn_ent:
    push bc
    push hl
    call ent_free
    pop hl
    pop bc
    ret nc
    ; IY = ranura
    ld a,(hl)
    ld (iy+E_XL),a
    inc hl
    ld a,(hl)
    ld (iy+E_XH),a
    inc hl
    ld a,(hl)
    ld (iy+E_Y),a
    ld (iy+E_A),a
    inc hl
    ld a,(hl)
    ld (iy+E_TYPE),a
    ld (iy+E_SPAWN),c
    ld e,a
    ld d,0
    push hl
    ld hl,ent_hp
    add hl,de
    ld a,(hl)
    ld (iy+E_HP),a
    pop hl
    xor a
    ld (iy+E_STATE),a
    ld (iy+E_XF),a
    ld (iy+E_YF),a
    ld (iy+E_VY),a
    ld (iy+E_B),a
    ld (iy+E_ANIM),a
    ld a,30
    ld (iy+E_TIMER),a
    ; mirar hacia Wong
    push ix
    push iy
    pop ix
    call ent_dx_wong
    ld a,h
    rlca
    and 1
    ld (ix+E_DIR),a
    ld a,8
    jr z,.r
    ld a,-8
.r:
    ld (ix+E_VX),a
    pop ix
    ld b,0
    ld hl,spawn_state
    add hl,bc
    ld (hl),1
    ret

; ent_free: IY = ranura libre, carry si se encontro
ent_free:
    ld iy,ent_base
    ld b,ENT_N
    ld de,ENT_SZ
.lp:
    ld a,(iy+E_TYPE)
    or a
    jr z,.ok
    add iy,de
    djnz .lp
    or a
    ret
.ok:
    scf
    ret

; ents_channel_changed: las entidades que no existen en el nuevo canal se desvanecen
ents_channel_changed:
    call chbit
    ld (tmp1),a
    ld ix,ent_base
    ld b,ENT_N
.lp:
    push bc
    ld a,(ix+E_TYPE)
    or a
    jr z,.nx
    cp ET_PUFF
    jr z,.nx
    cp ET_EXPL
    jr z,.nx
    ld a,(ix+E_SPAWN)
    cp $FF
    jr z,.nx
    ; mascara = lv1_spawns + idx*5 + 4
    ld l,a
    ld h,0
    ld d,h
    ld e,l
    add hl,hl
    add hl,hl
    add hl,de
    ld de,lv1_spawns+4
    add hl,de
    ld a,(tmp1)
    and (hl)
    jr nz,.nx
    ld a,(ix+E_SPAWN)
    ld l,a
    ld h,0
    ld de,spawn_state
    add hl,de
    ld (hl),0
    ld (ix+E_TYPE),ET_PUFF
    ld (ix+E_TIMER),16
    ld (ix+E_A),0
.nx:
    pop bc
    ld de,ENT_SZ
    add ix,de
    djnz .lp
    ret

; ------------------------------------------------------------------ actualizacion
ents_update:
    call spawn_check
    ld ix,ent_base
    ld b,ENT_N
.lp:
    push bc
    ld a,(ix+E_TYPE)
    or a
    jr z,.nx
    cp ET_PUFF
    jr z,.go
    cp ET_EXPL
    jr z,.go
    ; fuera de rango -> desaparecer
    ld a,(arena_lock)
    or a
    jr nz,.go
    call ent_x
    ld de,(camx)
    or a
    sbc hl,de
    ld de,48
    add hl,de
    ld a,h
    or a
    jr z,.go
    dec a
    jr nz,.despawn
    ld a,l
    cp $60
    jr nc,.despawn
.go:
    ld a,(ix+E_B)
    or a
    jr z,.nf
    dec (ix+E_B)
.nf:
    inc (ix+E_ANIM)
    ld a,(ix+E_TYPE)
    add a,a
    ld l,a
    ld h,0
    ld de,ent_upd_tbl
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    call call_hl
.nx:
    pop bc
    ld de,ENT_SZ
    add ix,de
    djnz .lp
    ret
.despawn:
    call ent_release
    jr .nx

ent_release:
    ld a,(ix+E_SPAWN)
    cp $FF
    jr z,.f
    ld l,a
    ld h,0
    ld de,spawn_state
    add hl,de
    ld a,(hl)
    cp 2
    jr z,.f
    ld (hl),0
.f:
    ld (ix+E_TYPE),0
    ret

ent_upd_tbl:
    dw 0, tv_update, mascot_update, ghost_update, battery_update, puff_update, puff_update
    dw insp_update, robot_update, pres_update, ant_update

; contacto con Wong -> dano
ent_touch:
    ld a,(pdead)
    or a
    ret nz
    call wong_box_a
    call ent_box_b
    call overlap
    ret nc
    jp player_hurt

; ---------------- TV hostil
tv_update:
    ld a,(ix+E_STATE)
    or a
    jr z,.walk
    dec a
    jr z,.alert
    dec a
    jr z,.charge
    ; recuperacion
    dec (ix+E_TIMER)
    jr nz,.touch
    ld (ix+E_STATE),0
    ld a,8
    ld (ix+E_VX),a
    ld a,(ix+E_DIR)
    or a
    jr z,.touch
    ld (ix+E_VX),-8
    jr .touch
.walk:
    call walker_blocked
    call nz,turn
    call ent_move_x
    ; deteccion de Wong
    ld a,(pdead)
    or a
    jr nz,.touch
    call ent_dx_wong
    push hl
    call abs16
    ld a,h
    or a
    pop hl
    jr nz,.touch
    ld a,l
    push af
    call abs16
    ld a,l
    pop bc
    cp 72
    jr nc,.touch
    ld a,(ix+E_Y)
    add a,8
    ld b,a
    ld a,(py+1)
    add a,12
    sub b
    jr nc,.pos
    neg
.pos:
    cp 20
    jr nc,.touch
    ; mirar hacia Wong y avisar
    call ent_dx_wong
    ld a,h
    rlca
    and 1
    ld (ix+E_DIR),a
    ld (ix+E_STATE),1
    ld a,(difficulty)
    add a,a
    add a,a
    ld b,a
    ld a,26
    sub b
    ld (ix+E_TIMER),a
    jr .touch
.alert:
    dec (ix+E_TIMER)
    jr nz,.touch
    ld (ix+E_STATE),2
    ld (ix+E_TIMER),50
    ld a,(difficulty)
    add a,a
    add a,a
    add a,a
    add a,44
    ld b,a
    ld a,(ix+E_DIR)
    or a
    ld a,b
    jr z,.cv
    neg
.cv:
    ld (ix+E_VX),a
    jr .touch
.charge:
    call walker_blocked
    jr nz,.stop
    call ent_move_x
    dec (ix+E_TIMER)
    jr nz,.touch
.stop:
    ld (ix+E_STATE),3
    ld (ix+E_TIMER),40
.touch:
    jp ent_touch

; ---------------- mascota publicitaria
mascot_update:
    ld a,(ix+E_STATE)
    or a
    jr nz,.air
    dec (ix+E_TIMER)
    jp nz,ent_touch
    ; saltar hacia Wong
    ld (ix+E_STATE),1
    ld (ix+E_VY),-58
    call ent_dx_wong
    ld a,h
    rlca
    and 1
    ld (ix+E_DIR),a
    ld a,14
    jr z,.v
    ld a,-14
.v:
    ld (ix+E_VX),a
    jp ent_touch
.air:
    ld a,(ix+E_VY)
    add a,4
    cp 64
    jr c,.vy
    bit 7,a
    jr nz,.vy
    ld a,64
.vy:
    ld (ix+E_VY),a
    ; x con pared
    call ent_x
    ld a,(ix+E_DIR)
    or a
    jr nz,.wl
    ld de,15
    add hl,de
    jr .wc
.wl:
    dec hl
.wc:
    ld a,(ix+E_Y)
    add a,8
    call get_cls
    call is_solid
    jr z,.nox
    call ent_move_x
.nox:
    call ent_move_y
    ld a,(ix+E_VY)
    bit 7,a
    jp nz,ent_touch
    ; suelo
    call ent_x
    ld de,8
    add hl,de
    ld a,(ix+E_Y)
    add a,16
    call get_cls
    or a
    jp z,.nog
    cp C_RELAY
    jp z,.nog
    cp C_HAZ
    jp z,.nog
    ld a,(ix+E_Y)
    add a,16
    sub 16
    and $F8
    add a,16
    sub 16
    ld (ix+E_Y),a
    ld (ix+E_YF),0
    ld (ix+E_VY),0
    ld (ix+E_STATE),0
    call rand
    and 31
    add a,50
    ld (ix+E_TIMER),a
    ; lanzar cupon si Wong esta cerca
    call ent_dx_wong
    push hl
    call abs16
    ld a,h
    or a
    pop hl
    jp nz,ent_touch
    ld a,l
    push hl
    call abs16
    ld a,l
    pop hl
    cp 150
    jp nc,ent_touch
    ld a,h
    rlca
    ld b,22
    jr nc,.cr
    ld b,-22
.cr:
    ld a,(difficulty)
    cp 2
    jr c,.cn
    ld a,b
    sra a
    sra a
    add a,b
    ld b,a
.cn:
    ld c,-40
    call ent_x
    ld de,4
    add hl,de
    ld a,(ix+E_Y)
    call eb_spawn
    jp ent_touch
.nog:
    ld a,(ix+E_Y)
    cp 200
    jp c,ent_touch
    jp ent_release

; ---------------- TV fantasma
ghost_update:
    inc (ix+E_TIMER)
    ; perseguir lentamente
    call ent_dx_wong
    bit 7,h
    jr nz,.neg
    ld a,h
    or a
    jr nz,.pr
    ld a,l
    cp 6
    jr c,.y
.pr:
    ld (ix+E_VX),8
    jr .mv
.neg:
    ld (ix+E_VX),-8
.mv:
    call ent_move_x
.y:
    ld a,(ix+E_TIMER)
    rrca
    and 31
    ld l,a
    ld h,0
    ld de,sine32
    add hl,de
    ld a,(hl)
    add a,(ix+E_A)
    ld (ix+E_Y),a
    jp ent_touch

sine32:
    db 0,2,3,5,6,7,8,8,8,8,7,6,5,3,2,0
    db 0,-2,-3,-5,-6,-7,-8,-8,-8,-8,-7,-6,-5,-3,-2,0

; ---------------- bateria
battery_update:
    ld a,(ix+E_SPAWN)
    cp $FF
    jr nz,.t
    dec (ix+E_TIMER)
    jp z,ent_release
.t:
    ld a,(pdead)
    or a
    ret nz
    call wong_box_a
    call ent_box_b
    call overlap
    ret nc
    ; recoger
    ld a,SFX_PICKUP
    call sfx_play
    ld a,(hp_max)
    ld b,a
    ld a,(hp)
    cp b
    jr nc,.pts
    inc a
    ld (hp),a
    ld hl,hud_dirty
    set 1,(hl)
    jr .done
.pts:
    ld de,$0050
    call add_score
.done:
    ld a,(ix+E_SPAWN)
    cp $FF
    jr z,.f
    ld l,a
    ld h,0
    ld de,spawn_state
    add hl,de
    ld (hl),2
.f:
    ld (ix+E_TYPE),0
    ret

; ---------------- humo / explosion
puff_update:
    dec (ix+E_TIMER)
    ret nz
    ld a,(ix+E_A)
    or a
    jr z,.free
    ; convertirse en bateria soltada
    ld (ix+E_TYPE),ET_BATTERY
    ld (ix+E_SPAWN),$FF
    ld (ix+E_TIMER),250
    ld a,(ix+E_Y)
    add a,8
    ld (ix+E_Y),a
    ld a,(ix+E_XL)
    add a,4
    ld (ix+E_XL),a
    ret nc
    inc (ix+E_XH)
    ret
.free:
    ld (ix+E_TYPE),0
    ret

; ent_hit: IX = entidad alcanzada por un disparo
ent_hit:
    ld (ix+E_B),8
    dec (ix+E_HP)
    jr z,ent_kill
    ld a,SFX_HIT
    jp sfx_play
ent_kill:
    ld a,(ix+E_TYPE)
    add a,a
    ld l,a
    ld h,0
    ld de,ent_pts
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    call add_score
    ld a,SFX_EXPLODE
    call sfx_play
    ld a,(ix+E_SPAWN)
    cp $FF
    jr z,.ns
    ld l,a
    ld h,0
    ld de,spawn_state
    add hl,de
    ld (hl),2
.ns:
    ld (ix+E_TYPE),ET_EXPL
    ld (ix+E_TIMER),16
    ld (ix+E_B),0
    call rand
    and 7
    ld a,0
    jr nz,.nd
    inc a
.nd:
    ld (ix+E_A),a
    ret

; ------------------------------------------------------------------ dibujo
ents_draw:
    ld a,(frame_lo)
    and 7
    ld c,a
    ld b,ENT_N
.lp:
    push bc
    ld l,c
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,ent_base
    add hl,de
    push hl
    pop ix
    ld a,(ix+E_TYPE)
    or a
    call nz,ent_draw1
    pop bc
    ld a,c
    inc a
    and 7
    ld c,a
    djnz .lp
    ret

ent_draw1:
    ld a,(ix+E_B)
    and 2
    ret nz
    call ent_x
    ld de,(camx)
    or a
    sbc hl,de
    ld a,(ix+E_Y)
    ld d,a
    ld a,(ix+E_TYPE)
    cp ET_TV
    jr z,.tv
    cp ET_MASCOT
    jr z,.mas
    cp ET_GHOST
    jr z,.gh
    cp ET_BATTERY
    jr z,.bat
    cp ET_PUFF
    jr z,.puff
    cp ET_INSP
    jr z,.insp
    cp ET_ROBOT
    jr z,.rob
    cp ET_PRES
    jr z,.pres
    cp ET_ANT
    jr z,.ant
    ; explosion
    ld a,(ix+E_TIMER)
    and 4
    ld c,S_EXPL0
    jr z,.p16
    ld c,S_EXPL1
    jr .p16
.puff:
    ld a,(ix+E_TIMER)
    and 4
    ld c,S_PUFF0
    jr z,.p16
    ld c,S_PUFF1
    jr .p16
.tv:
    ld a,(ix+E_STATE)
    cp 1
    jr nz,.tw
    ld a,(ix+E_ANIM)
    and 4
    ld c,S_TV2
    jr z,.p16
.tw:
    ld a,(ix+E_ANIM)
    and 8
    ld c,S_TV0
    jr z,.p16
    ld c,S_TV1
    jr .p16
.mas:
    ld a,(ix+E_STATE)
    or a
    ld c,S_MASCOT0
    jr z,.p16
    ld c,S_MASCOT1
    jr .p16
.gh:
    ld a,(ix+E_ANIM)
    and 8
    ld c,S_GHOST0
    jr z,.p16
    ld c,S_GHOST1
.p16:
    jp put16
.insp:
    ld a,(ix+E_STATE)
    or a
    ld c,S_INSP2
    jr nz,.p16
    ld a,(ix+E_ANIM)
    and 8
    ld c,S_INSP0
    jr z,.p16
    ld c,S_INSP1
    jr .p16
.rob:
    ld a,(ix+E_STATE)
    or a
    ld c,S_ROBOT0
    jr z,.p16
    ld a,(ix+E_ANIM)
    and 4
    jr z,.p16
    ld c,S_ROBOT1
    jr .p16
.pres:
    ld a,(ix+E_STATE)
    or a
    ld c,S_PRES0
    jr z,.p16
    ld c,S_PRES1
    jr .p16
.ant:
    ld a,(ix+E_STATE)
    or a
    ld c,S_ANT0
    jr z,.p16
    ld a,(ix+E_TIMER)
    and 4
    jr z,.p16
    ld c,S_ANT1
    jr .p16
.bat:
    ld a,(ix+E_SPAWN)
    cp $FF
    jr nz,.bs
    ld a,(ix+E_TIMER)
    cp 60
    jr nc,.bs
    and 4
    ret nz
.bs:
    ld a,(ix+E_ANIM)
    and 16
    jr z,.bb
    dec d
.bb:
    ld c,S_BATTERY
    jp put8

; ------------------------------------------------------------------ balas del jugador
pb_update:
    ld iy,pb_base
    ld b,PB_N
.lp:
    push bc
    ld a,(iy+0)
    or a
    jp z,.nx
    ; mover
    ld a,(iy+4)
    ld e,a
    rla
    sbc a,a
    ld d,a
    ld l,(iy+1)
    ld h,(iy+2)
    add hl,de
    ld (iy+1),l
    ld (iy+2),h
    ld a,(iy+3)
    add a,(iy+5)
    ld (iy+3),a
    cp 16
    jp c,.kill
    cp 190
    jp nc,.kill
    ; en pantalla?
    ld de,(camx)
    or a
    sbc hl,de
    ld a,h
    or a
    jp nz,.kill
    ; pared (en la arena del jefe las balas atraviesan su estructura)
    ld a,(arena_lock)
    or a
    jr nz,.nowall
    ld l,(iy+1)
    ld h,(iy+2)
    ld de,4
    add hl,de
    ld a,(iy+3)
    add a,4
    call get_cls
    call is_solid
    jp z,.kill
.nowall:
    ; caja de la bala
    ld l,(iy+1)
    ld h,(iy+2)
    inc hl
    ld (ov_ax),hl
    ld a,6
    ld (ov_aw),a
    ld a,(iy+3)
    inc a
    ld (ov_ay),a
    ld a,6
    ld (ov_ah),a
    ; jefe
    ld a,(boss_state)
    cp 2
    jr nz,.nb
    call boss_bullet
    jr c,.kill
.nb:
    ; enemigos
    ld ix,ent_base
    ld b,ENT_N
.el:
    push bc
    ld a,(ix+E_TYPE)
    or a
    jr z,.en
    call is_foe
    jr nz,.en
    call ent_box_b
    call overlap
    jr nc,.en
    pop bc
    call insp_guard
    jr c,.kill
    call ent_hit
    jr .kill
.en:
    pop bc
    ld de,ENT_SZ
    add ix,de
    djnz .el
    ; cupones
    ld ix,eb_base
    ld b,EB_N
.cl:
    ld a,(ix+0)
    or a
    jr z,.cn
    cp EB_WHEEL
    jr z,.cn
    cp EB_HEAD
    jr z,.cn
    push bc
    call eb_box_b
    call overlap
    pop bc
    jr nc,.cn
    ld (ix+0),0
    ld de,$0001
    call add_score
    ld a,SFX_HIT
    call sfx_play
    jr .kill
.cn:
    ld de,EB_SZ
    add ix,de
    djnz .cl
    jr .nx
.kill:
    ld (iy+0),0
.nx:
    pop bc
    ld de,PB_SZ
    add iy,de
    dec b
    jp nz,.lp
    ret

pb_draw:
    ld iy,pb_base
    ld b,PB_N
.lp:
    push bc
    ld a,(iy+0)
    or a
    jr z,.nx
    ld l,(iy+1)
    ld h,(iy+2)
    ld de,(camx)
    or a
    sbc hl,de
    ld a,(iy+3)
    ld d,a
    ld a,(iy+5)
    or a
    ld c,S_BOLTH
    jr z,.h
    ld c,S_BOLTV
.h:
    call put8
.nx:
    pop bc
    ld de,PB_SZ
    add iy,de
    djnz .lp
    ret

; ------------------------------------------------------------------ balas enemigas (cupones)
; eb_spawn: HL = x, A = y, B = vx (1/16), C = vy (1/16)
eb_spawn:
    push ix
    push af
    ld ix,eb_base
    ld de,EB_SZ
    ld a,EB_N
.lp:
    push af
    ld a,(ix+0)
    or a
    jr z,.ok
    pop af
    add ix,de
    dec a
    jr nz,.lp
    pop af
    pop ix
    ret
.ok:
    pop af
    pop af
    push af
    ld a,(eb_type_tmp)
    or a
    jr nz,.t
    ld a,EB_COUPON
.t:
    ld (ix+0),a
    pop af
    ld (ix+1),l
    ld (ix+2),h
    ld (ix+3),a
    ld (ix+4),b
    ld (ix+5),c
    ld (ix+6),0
    ld (ix+7),0
    pop ix
    ret

eb_update:
    ld ix,eb_base
    ld b,EB_N
.lp:
    push bc
    ld a,(ix+0)
    or a
    jp z,.nx
    ; gravedad solo para cupones y monedas
    ld a,(ix+0)
    cp EB_WHEEL
    jr z,.nograv
    cp EB_HEAD
    jr z,.nograv
    cp EB_ORB
    jr z,.nograv
    ; las monedas rebotan una vez en el suelo
    cp EB_COIN
    jr nz,.nb
    ld a,(ix+3)
    cp 151
    jr c,.nb
    ld a,(ix+5)
    bit 7,a
    jr nz,.nb
    ld (ix+0),EB_COIN2
    ld (ix+5),-30
    ld a,(ix+4)
    or a
    jr nz,.nb
    ld (ix+4),20
    call rand
    and 1
    jr z,.nb
    ld (ix+4),-20
.nb:
    ld a,(ix+5)
    add a,3
    bit 7,a
    jr nz,.g
    cp 56
    jr c,.g
    ld a,56
.g:
    ld (ix+5),a
.nograv:
    ; x
    ld a,(ix+4)
    ld l,a
    ld h,0
    bit 7,a
    jr z,.p
    dec h
.p:
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,h
    rla
    sbc a,a
    ld c,a
    ld a,(ix+6)
    add a,l
    ld (ix+6),a
    ld a,(ix+1)
    adc a,h
    ld (ix+1),a
    ld a,(ix+2)
    adc a,c
    ld (ix+2),a
    ; y
    ld a,(ix+5)
    ld l,a
    ld h,0
    bit 7,a
    jr z,.q
    dec h
.q:
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,(ix+7)
    add a,l
    ld (ix+7),a
    ld a,(ix+3)
    adc a,h
    ld (ix+3),a
    cp 192
    jr nc,.kill
    cp 8
    jr c,.kill
    ; pantalla
    ld l,(ix+1)
    ld h,(ix+2)
    ld de,(camx)
    or a
    sbc hl,de
    ld a,h
    or a
    jr nz,.kill
    ; impacto con Wong
    ld a,(pdead)
    or a
    jr nz,.nx
    call wong_box_a
    call eb_box_b
    call overlap
    jr nc,.nx
    call player_hurt
.kill:
    ld (ix+0),0
.nx:
    pop bc
    ld de,EB_SZ
    add ix,de
    dec b
    jp nz,.lp
    ret

eb_draw:
    ld ix,eb_base
    ld b,EB_N
.lp:
    push bc
    ld a,(ix+0)
    or a
    jr z,.nx
    ld l,(ix+1)
    ld h,(ix+2)
    ld de,(camx)
    or a
    sbc hl,de
    ld a,(ix+3)
    ld d,a
    ld a,(ix+0)
    cp EB_WHEEL
    jr z,.wh
    cp EB_HEAD
    jr z,.hd
    ld c,S_COUPON
    cp EB_COUPON
    jr z,.p8
    ld c,S_COIN
    cp EB_COIN
    jr z,.p8
    cp EB_COIN2
    jr z,.p8
    ld c,S_ORB
.p8:
    call put8
    jr .nx
.wh:
    ld a,(frame_lo)
    and 4
    ld c,S_WHEEL0
    jr z,.w
    ld c,S_WHEEL1
.w:
    call put16
    jr .nx
.hd:
    ld c,S_HEADLINE
    call put8
    ld de,8
    add hl,de
    ld a,(ix+3)
    ld d,a
    ld c,S_HEADLINE+1
    call put8
.nx:
    pop bc
    ld de,EB_SZ
    add ix,de
    djnz .lp
    ret

; eb_box_b: caja B del proyectil IX segun su tipo
eb_box_b:
    ld a,(ix+0)
    ld e,a
    ld d,0
    ld hl,eb_boxes-4
    add hl,de
    add hl,de
    add hl,de
    add hl,de
    ld a,(hl)           ; dx
    inc hl
    push hl
    ld l,(ix+1)
    ld h,(ix+2)
    add a,l
    ld l,a
    jr nc,.n
    inc h
.n:
    ld (ov_bx),hl
    pop hl
    ld a,(hl)
    ld (ov_bw),a
    inc hl
    ld a,(hl)
    add a,(ix+3)
    ld (ov_by),a
    inc hl
    ld a,(hl)
    ld (ov_bh),a
    ret

; caja por tipo: dx, ancho, dy, alto
eb_boxes:
    db 1,6,2,4          ; cupon
    db 1,6,1,6          ; moneda
    db 2,12,2,12        ; rueda
    db 1,14,1,6         ; titular
    db 1,6,1,6          ; orbe
    db 1,6,1,6          ; moneda rebotada

; ------------------------------------------------------------------ enemigos de las fases 2-5
; insp_guard: IX = enemigo alcanzado, IY = bala. Carry si el inspector bloquea el disparo.
insp_guard:
    ld a,(ix+E_TYPE)
    cp ET_INSP
    jr nz,.no
    ld a,(ix+E_STATE)
    cp 1
    jr nz,.no
    ld a,(iy+4)             ; dx de la bala
    or a
    jr z,.no                ; disparo vertical: entra
    rlca
    and 1                   ; 1 = la bala va a la izquierda
    xor (ix+E_DIR)          ; dir 0 = mira a la derecha
    jr z,.no                ; viene por detras
    ld a,SFX_PING
    call sfx_play
    scf
    ret
.no:
    or a
    ret

face_wong:
    call ent_dx_wong
    ld a,h
    rlca
    and 1
    ld (ix+E_DIR),a
    ret

; ---------------- inspector del metro: se acerca despacio, se planta y bloquea por delante
insp_update:
    ld a,(ix+E_STATE)
    or a
    jr nz,.guard
    ld a,(ix+E_ANIM)
    and 31
    jr nz,.mv
    call face_wong
    ld a,6
    jr z,.v
    ld a,-6
.v:
    ld (ix+E_VX),a
.mv:
    call walker_blocked
    jr nz,.st
    call ent_move_x
.st:
    dec (ix+E_TIMER)
    jp nz,ent_touch
    ld (ix+E_STATE),1
    ld (ix+E_TIMER),60
    call face_wong
    jp ent_touch
.guard:
    dec (ix+E_TIMER)
    jp nz,ent_touch
    ld (ix+E_STATE),0
    call rand
    and 63
    add a,70
    ld (ix+E_TIMER),a
    jp ent_touch

; ---------------- robot de mantenimiento: patrulla, se para a "reparar" e invoca un televisor
robot_update:
    ld a,(ix+E_STATE)
    or a
    jr nz,.repair
    call walker_blocked
    call nz,turn
    call ent_move_x
    dec (ix+E_TIMER)
    jp nz,ent_touch
    ld (ix+E_STATE),1
    ld (ix+E_TIMER),60
    jp ent_touch
.repair:
    dec (ix+E_TIMER)
    jp nz,ent_touch
    ld (ix+E_STATE),0
    ld (ix+E_TIMER),200
    ; invocar un televisor a su lado
    push ix
    call ent_free
    pop ix
    jp nc,ent_touch
    ld (iy+E_TYPE),ET_TV
    ld (iy+E_SPAWN),$FF
    ld (iy+E_HP),1
    ld (iy+E_STATE),3
    ld (iy+E_TIMER),30
    ld (iy+E_VX),0
    ld (iy+E_B),0
    ld (iy+E_XF),0
    ld (iy+E_YF),0
    ld a,(ix+E_Y)
    ld (iy+E_Y),a
    ld a,(ix+E_DIR)
    ld (iy+E_DIR),a
    ld l,(ix+E_XL)
    ld h,(ix+E_XH)
    ld de,-16
    or a
    jr nz,.l
    ld de,16
.l:
    add hl,de
    ld (iy+E_XL),l
    ld (iy+E_XH),h
    ld a,SFX_PICKUP
    call sfx_play
    jp ent_touch

; ---------------- presentador portatil: flota y dispara titulares
pres_update:
    inc (ix+E_ANIM)
    ld a,(ix+E_ANIM)
    rrca
    rrca
    and 15
    ld l,a
    ld h,0
    ld de,sine32
    add hl,de
    ld a,(hl)
    sra a
    add a,(ix+E_A)
    ld (ix+E_Y),a
    ; acercarse si esta lejos
    call ent_dx_wong
    push hl
    call abs16
    ld a,h
    or a
    jr nz,.far
    ld a,l
    cp 90
    jr c,.near
.far:
    pop hl
    ld a,h
    rlca
    ld a,8
    jr nc,.v
    ld a,-8
.v:
    ld (ix+E_VX),a
    call ent_move_x
    jr .shoot
.near:
    pop hl
.shoot:
    call face_wong
    dec (ix+E_TIMER)
    jr z,.fire
    ld a,(ix+E_TIMER)
    cp 20
    jr nc,.t
    ld (ix+E_STATE),1
    jp ent_touch
.t:
    ld (ix+E_STATE),0
    jp ent_touch
.fire:
    ld (ix+E_TIMER),110
    ld (ix+E_STATE),0
    ld a,EB_HEAD
    ld (eb_type_tmp),a
    call ent_x
    ld a,(ix+E_DIR)
    or a
    ld b,30
    jr z,.d
    ld b,-30
.d:
    ld c,0
    ld a,(ix+E_Y)
    add a,4
    call eb_spawn
    xor a
    ld (eb_type_tmp),a
    ld a,SFX_SHOOT
    call sfx_play
    jp ent_touch

; ---------------- antena parasita: inmovil; su pulso cambia el canal de Wong si esta cerca
ant_update:
    dec (ix+E_TIMER)
    jr nz,.t
    ld (ix+E_TIMER),200
    ; pulso
    call ent_dx_wong
    call abs16
    ld a,h
    or a
    jp nz,ent_touch
    ld a,l
    cp 64
    jp nc,ent_touch
    ld a,(py+1)
    sub (ix+E_Y)
    jr nc,.p
    neg
.p:
    cp 48
    jp nc,ent_touch
    ld a,(pdead)
    or a
    jp nz,ent_touch
    xor a
    ld (ch_cooldown),a
    call switch_channel
    ld hl,msg_ant
    call show_msg
    jp ent_touch
.t:
    ld a,(ix+E_TIMER)
    cp 40
    ld (ix+E_STATE),0
    jp nc,ent_touch
    ld (ix+E_STATE),1
    cp 39
    ld a,SFX_ALARM
    call z,sfx_play
    jp ent_touch

msg_ant: db "¡LA ANTENA TE CAMBIA DE CANAL!",0

; ------------------------------------------------------------------ marcas sobre los reles apagados
relay_marks:
    ld a,(frame_lo)
    and 16
    ret nz              ; parpadeo lento
    ld c,0
.lp:
    ld a,c
    cp 3
    ret z
    ld a,(relay_flags)
    ld b,c
    inc b
.rs:
    rrca
    djnz .rs
    jr c,.nx
    push bc
    ld l,c
    ld h,0
    add hl,hl
    ld de,lv1_relays
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,4
    add hl,de
    ld de,(camx)
    or a
    sbc hl,de
    ld a,b
    add a,a
    add a,a
    add a,a
    add a,6
    ld d,a
    ld c,S_ARROW
    call put8
    pop bc
.nx:
    inc c
    jr .lp
