; boss.asm - motor de jefes de HONG KONG 98
; Cada jefe: estructura de tiles en la arena (del banco de la fase), un nucleo 2x2 que se
; abre (punto debil), nodos opcionales y una lista de ataques que se repite.

SH_L_X      equ 50
SH_R_X      equ 198
SH_Y        equ 60
A_STEPS     equ 14
A_PROG      equ 15

ATK_ARMS    equ 0
ATK_RAIN    equ 1
ATK_OPEN    equ 2
ATK_WHEEL   equ 3
ATK_SPIT    equ 4
ATK_HEAD    equ 5
ATK_RING    equ 6
ATK_WAIT    equ 7
ATK_END     equ $FF

; tipos de proyectil enemigo
EB_COUPON   equ 1
EB_COIN     equ 2
EB_WHEEL    equ 3
EB_HEAD     equ 4
EB_ORB      equ 5
EB_COIN2    equ 6       ; moneda que ya ha rebotado

; ------------------------------------------------------------------ tablas por jefe (fase 1..5)
boss_hp_tbl:    db 24,28,32,36,44
boss_drop_y:    db 96,104,56,72,96
boss_drop_t:    db EB_COUPON,EB_COUPON,EB_COIN,EB_HEAD,EB_ORB
boss_spit_t:    db EB_COUPON,EB_COUPON,EB_COIN,EB_ORB,EB_ORB
boss_pat_tbl:   dw pat1,pat2,pat3,pat4,pat5a
boss_names:     dw bn1,bn2,bn3,bn4,bn5
bn1: db "ANUNCIO MECÁNICO",0
bn2: db "TREN CON BOCA",0
bn3: db "CAJA REGISTRADORA",0
bn4: db "PRESENTADOR ETERNO",0
bn5: db "CARTA DE AJUSTE",0
boss_alerts:    dw ba1,ba2,ba3,ba4,ba5
ba1: db "¡ALERTA! ¡ANUNCIO MECÁNICO!",0
ba2: db "¡EL TREN TIENE HAMBRE!",0
ba3: db "¡TODO DEBE SER VENDIDO!",0
ba4: db "¡ÚLTIMA HORA: USTED!",0
ba5: db "¡AJUSTE SU SEÑAL!",0

pat1:   db ATK_ARMS,0, ATK_RAIN,5, ATK_OPEN,38, ATK_END
pat2:   db ATK_WHEEL,3, ATK_SPIT,3, ATK_OPEN,30, ATK_WHEEL,4, ATK_OPEN,26, ATK_END
pat3:   db ATK_RAIN,6, ATK_SPIT,4, ATK_OPEN,32, ATK_RAIN,8, ATK_SPIT,6, ATK_OPEN,28, ATK_END
pat4:   db ATK_HEAD,4, ATK_SPIT,3, ATK_OPEN,30, ATK_HEAD,6, ATK_RAIN,4, ATK_OPEN,26, ATK_END
pat5a:  db ATK_RING,2, ATK_RAIN,4, ATK_WAIT,40, ATK_HEAD,3, ATK_RING,3, ATK_WAIT,30, ATK_END
pat5b:  db ATK_RING,3, ATK_HEAD,4, ATK_RING,4, ATK_RAIN,6, ATK_WHEEL,2, ATK_END

; ------------------------------------------------------------------ inicio
boss_start:
    ld a,1
    ld (boss_state),a
    ld hl,100
    ld (boss_timer),hl
    call snd_stop
    ld a,SFX_ALARM
    call sfx_play
    ld a,(cur_level)
    dec a
    ld (boss_type),a
    ld e,a
    ld d,0
    ld hl,boss_hp_tbl
    add hl,de
    ld b,(hl)
    ld a,(difficulty)
    add a,a
    add a,a
    add a,a
    add a,b
    ld (boss_hp),a
    ld (boss_hp_max),a
    xor a
    ld (core_open),a
    ld (boss_cycle),a
    ld (atk_state),a
    ; nodos (fase 5)
    ld a,(LV_NNODES)
    ld (nodes_left),a
    ld a,6
    ld (node_hp),a
    ld (node_hp+1),a
    ld (node_hp+2),a
    ld (node_hp+3),a
    ld a,(boss_type)
    call boss_pat_ptr
    ld (pat_base),hl
    ld (pat_ptr),hl
    ld ix,arm_base
    ld a,SH_L_X
    call arm_init
    ld ix,arm_base+ARM_SZ
    ld a,SH_R_X
    call arm_init
    ld a,(boss_type)
    add a,a
    ld l,a
    ld h,0
    ld de,boss_alerts
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    jp show_msg

boss_pat_ptr:       ; A = tipo -> HL = patron
    add a,a
    ld l,a
    ld h,0
    ld de,boss_pat_tbl
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ret

boss_name_ptr:
    ld a,(boss_type)
    add a,a
    ld l,a
    ld h,0
    ld de,boss_names
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ret

arm_init:
    ld (ix+A_SX),a
    ld (ix+A_X+1),a
    ld (ix+A_X),0
    ld a,SH_Y
    ld (ix+A_SY),a
    ld (ix+A_Y+1),a
    ld (ix+A_Y),0
    xor a
    ld (ix+A_STATE),a
    ld (ix+A_HOT),a
    ld (ix+A_PROG),a
    ret

; color 8 de la paleta del canal actual (bombillas / marco)
chan_color8:
    ld a,(channel)
    ld hl,LV_PALS+8
    dec a
    jr z,.s
    ld hl,LV_PALS+24
    dec a
    jr z,.s
    ld hl,LV_PALS+40
.s:
    ld a,(hl)
    ret

set_pal8:
    ld (pal_buf+8),a
    ld a,1
    ld (pal_dirty),a
    ret

; aviso: alternancia suave del color 8 (cada 8 frames, sin estroboscopio)
bulbs_blink:
    ld a,(frame_lo)
    and 8
    ld a,$3F
    jr z,set_pal8
    call chan_color8
    jr set_pal8

bulbs_restore:
    call chan_color8
    jr set_pal8

; coordenadas de pantalla del nucleo
core_sx:            ; A = x pantalla
    ld a,(LV_CORE_COL)
    sub ARENA_COL
    add a,a
    add a,a
    add a,a
    ret
core_sy:
    ld a,(LV_CORE_ROW)
    add a,a
    add a,a
    add a,a
    add a,16
    ret

; ------------------------------------------------------------------ bucle
boss_update:
    ld a,(boss_state)
    or a
    ret z
    dec a
    jr z,.intro
    dec a
    jr z,.fight
    dec a
    jp z,boss_dying
    ret
.intro:
    call bulbs_blink
    ld hl,(boss_timer)
    dec hl
    ld (boss_timer),hl
    ld a,h
    or l
    ret nz
    call bulbs_restore
    ld a,2
    ld (boss_state),a
    ld a,MUS_BOSS
    call snd_play
    ld a,1
    ld (boss_bar_dirty),a
    jp atk_next_start
.fight:
    ld a,(boss_flash)
    or a
    jr z,.nf
    dec a
    ld (boss_flash),a
    call z,bulbs_restore
.nf:
    ld ix,arm_base
    call arm_update
    ld ix,arm_base+ARM_SZ
    call arm_update
    jp atk_run

; atk_next_start: lee el siguiente ataque del patron y lo inicia
atk_next_start:
    ld hl,(pat_ptr)
    ld a,(hl)
    cp ATK_END
    jr nz,.ok
    ld hl,boss_cycle
    inc (hl)
    ld hl,(pat_base)
    ld a,(hl)
.ok:
    ld (atk_id),a
    inc hl
    ld a,(hl)
    ld (atk_param),a
    inc hl
    ld (pat_ptr),hl
    xor a
    ld (atk_state),a
    ld (atk_count),a
    ld hl,0
    ld (boss_timer),hl
    ld a,(atk_id)
    cp ATK_ARMS
    jp z,start_arms
    cp ATK_OPEN
    jr z,.open
    cp ATK_WAIT
    jr z,.wait
    ; ataques con aviso
    ld hl,36
    ld (boss_timer),hl
    ld a,SFX_ALARM
    jp sfx_play
.open:
    call core_open_now
    ld a,(atk_param)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    call boss_half
    jr nc,.o2
    ; con poca vida, ventana un 25% mas corta
    ld d,h
    ld e,l
    srl d
    rr e
    srl d
    rr e
    or a
    sbc hl,de
.o2:
    ld (boss_timer),hl
    ret
.wait:
    ld a,(atk_param)
    ld l,a
    ld h,0
    ld (boss_timer),hl
    ret

atk_run:
    ld a,(atk_id)
    cp ATK_ARMS
    jr z,.arms
    cp ATK_OPEN
    jr z,.open
    cp ATK_WAIT
    jr z,.wait
    ; fase de aviso
    ld a,(atk_state)
    or a
    jr nz,.act
    call bulbs_blink
    call timer_dec
    ret nz
    call bulbs_restore
    ld a,1
    ld (atk_state),a
    ld hl,1
    ld (boss_timer),hl
.act:
    ; disparar cada cierto tiempo hasta agotar atk_param
    call timer_dec
    ret nz
    ld a,(atk_count)
    ld b,a
    ld a,(atk_param)
    cp b
    jr z,.done
    ld hl,atk_count
    inc (hl)
    call atk_fire
    ret
.done:
    ld a,(atk_id)
    cp ATK_SPIT
    call z,core_close_if_temp
    jp atk_next_start
.arms:
    ld a,(arm_base+A_STATE)
    ld b,a
    ld a,(arm_base+ARM_SZ+A_STATE)
    or b
    ret nz
    jp atk_next_start
.open:
    ld a,(core_open)
    cp 2
    jp z,atk_next_start     ; nucleo abierto para siempre (fase 5)
    call timer_dec
    ret nz
    call core_close
    jp atk_next_start
.wait:
    call timer_dec
    ret nz
    jp atk_next_start

timer_dec:          ; Z cuando llega a 0
    ld hl,(boss_timer)
    ld a,h
    or l
    ret z
    dec hl
    ld (boss_timer),hl
    ld a,h
    or l
    ret

; atk_fire: un disparo del ataque actual; fija boss_timer al intervalo
atk_fire:
    ld a,(atk_id)
    cp ATK_RAIN
    jp z,fire_rain
    cp ATK_WHEEL
    jp z,fire_wheel
    cp ATK_SPIT
    jp z,fire_spit
    cp ATK_HEAD
    jp z,fire_head
    jp fire_ring

set_interval:       ; A = frames
    ld l,a
    ld h,0
    ld (boss_timer),hl
    ret

drop_type:
    ld a,(boss_type)
    ld e,a
    ld d,0
    ld hl,boss_drop_t
    add hl,de
    ld a,(hl)
    ld (eb_type_tmp),a
    ret

; lluvia: un objeto por disparo en una x aleatoria sobre la zona central
fire_rain:
    call drop_type
    ld a,(eb_type_tmp)
    cp EB_HEAD
    jr nz,.r
    ld a,EB_COUPON
    ld (eb_type_tmp),a
.r:
    ; uno de cada dos cae cerca de Wong; el resto, en cualquier punto de la pantalla
    ld a,(atk_count)
    and 1
    jr z,.any
    ld hl,(px)
    ld de,(camx)
    or a
    sbc hl,de
    call rand
    and 31
    sub 12
    add a,l
    jr .clamp
.any:
    call rand
.clamp:
    cp 8
    jr nc,.c1
    ld a,8
.c1:
    cp 240
    jr c,.c2
    ld a,240
.c2:
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    push hl
    ld a,(boss_type)
    ld e,a
    ld d,0
    ld hl,boss_drop_y
    add hl,de
    ld a,(hl)
    pop hl
    push af
    call rand
    and 15
    sub 8
    ld b,a
    ld c,0
    pop af
    call eb_spawn
    ld a,10
    jp set_interval

; ruedas: ruedan por el suelo desde el lado derecho hacia Wong
fire_wheel:
    ld a,EB_WHEEL
    ld (eb_type_tmp),a
    ld hl,(camx)
    ld de,226
    ld a,(boss_type)
    cp 4
    jr nz,.r
    ld de,8                 ; fase 5: desde la izquierda
.r:
    add hl,de
    ld b,-40
    ld a,(boss_type)
    cp 4
    jr nz,.v
    ld b,40
.v:
    call boss_half
    jr nc,.s
    ld a,b
    sra a
    sra a
    add a,b
    ld b,a
.s:
    ld c,0
    ld a,144
    call eb_spawn
    ld a,SFX_STOMP
    call sfx_play
    ld a,46
    jp set_interval

; escupitajo: proyectil en arco desde el nucleo hacia Wong
fire_spit:
    ld a,(atk_count)
    cp 1
    call z,core_open_temp
    ld a,(boss_type)
    ld e,a
    ld d,0
    ld hl,boss_spit_t
    add hl,de
    ld a,(hl)
    ld (eb_type_tmp),a
    call core_sx
    add a,4
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    push hl
    ; vx hacia Wong segun distancia
    ld hl,(px)
    ld de,(camx)
    or a
    sbc hl,de
    call core_sx
    ld b,a
    ld a,l
    sub b
    rra
    sra a
    ld b,a
    call rand
    and 7
    sub 4
    add a,b
    ld b,a
    ld c,-44
    ld a,(eb_type_tmp)
    cp EB_ORB
    jr nz,.g
    ld c,10
.g:
    call core_sy
    add a,4
    pop hl
    call eb_spawn
    ld a,SFX_HIT
    call sfx_play
    ld a,22
    jp set_interval

; titulares: rectangulos horizontales a dos alturas (saltar o agacharse)
fire_head:
    ld a,EB_HEAD
    ld (eb_type_tmp),a
    ld a,(atk_count)
    and 1
    ld a,150                ; bajo: saltar
    jr nz,.y
    ld a,137                ; medio: agacharse
.y:
    push af
    ld a,(atk_count)
    and 2
    ld hl,(camx)
    ld de,236
    ld b,-34
    jr z,.side
    ld de,4
    ld b,34
.side:
    add hl,de
    ld c,0
    pop af
    call eb_spawn
    ld a,SFX_SHOOT
    call sfx_play
    ld a,38
    jp set_interval

; anillo: 8 orbes en todas direcciones desde el nucleo
fire_ring:
    ld a,EB_ORB
    ld (eb_type_tmp),a
    ld hl,ring_dirs
    ld b,8
.lp:
    push bc
    push hl
    ld a,(hl)
    inc hl
    ld c,(hl)
    ld b,a
    push bc
    call core_sx
    add a,4
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    call core_sy
    add a,4
    pop bc
    call eb_spawn
    pop hl
    inc hl
    inc hl
    pop bc
    djnz .lp
    ld a,SFX_PING
    call sfx_play
    ld a,34
    jp set_interval

ring_dirs:
    db 28,0, 20,20, 0,28, -20,20, -28,0, -20,-20, 0,-28, 20,-20

; ------------------------------------------------------------------ nucleo
core_open_temp:
    ld a,(core_open)
    or a
    ret nz
    ld a,3
    ld (core_open),a
    jr core_patch_open

core_close_if_temp:
    ld a,(core_open)
    cp 3
    ret nz
    jr core_close

core_open_now:
    ld a,(core_open)
    cp 2
    ret z
    ld a,1
    ld (core_open),a
core_patch_open:
    ld hl,LV_CORE_O
    jr core_patch

core_close:
    ld a,(core_open)
    cp 2
    ret z
    xor a
    ld (core_open),a
    ld hl,LV_CORE_C
core_patch:
    ld a,(LV_CORE_COL)
    sub ARENA_COL
    ld d,a
    ld a,(LV_CORE_ROW)
    add a,2
    ld e,a
; patch4: HL = 4 tiles (si, sd, ii, id), D = col pantalla, E = fila pantalla
patch4:
    ld a,(hl)
    call patch_screen
    inc hl
    inc d
    ld a,(hl)
    call patch_screen
    inc hl
    dec d
    inc e
    ld a,(hl)
    call patch_screen
    inc hl
    inc d
    ld a,(hl)
    jp patch_screen

boss_half:
    ld a,(boss_hp_max)
    srl a
    ld b,a
    ld a,(boss_hp)
    cp b
    ret

; ------------------------------------------------------------------ brazos (fase 1)
start_arms:
    call boss_half
    ld a,32
    ld b,48
    jr nc,.n
    ld a,16
    ld b,1
.n:
    ld (arm_base+A_STEPS),a
    ld (arm_base+ARM_SZ+A_STEPS),a
    ld a,6
    ld (arm_base+A_STATE),a
    ld (arm_base+ARM_SZ+A_STATE),a
    ld a,1
    ld (arm_base+A_DELAY),a
    ld a,b
    ld (arm_base+ARM_SZ+A_DELAY),a
    ld a,(boss_cycle)
    and 1
    ret z
    ld a,b
    ld (arm_base+A_DELAY),a
    ld a,1
    ld (arm_base+ARM_SZ+A_DELAY),a
    ret

arm_update:
    ld a,(ix+A_STATE)
    or a
    ret z
    cp 6
    jr z,.delay
    cp 1
    jr z,.warn
    cp 2
    jr z,.ext
    cp 3
    jr z,.hold
    call arm_step_back
    dec (ix+A_PROG)
    jr nz,.touch
    ld (ix+A_STATE),0
    ld a,(ix+A_SX)
    ld (ix+A_X+1),a
    ld (ix+A_X),0
    ld a,(ix+A_SY)
    ld (ix+A_Y+1),a
    ld (ix+A_Y),0
    ret
.delay:
    dec (ix+A_DELAY)
    ret nz
    ld (ix+A_STATE),1
    ld (ix+A_TIMER),30
    ret
.warn:
    dec (ix+A_TIMER)
    ret nz
    ld hl,(px)
    ld de,(camx)
    or a
    sbc hl,de
    ld a,l
    cp 8
    jr nc,.t1
    ld a,8
.t1:
    cp 232
    jr c,.t2
    ld a,232
.t2:
    sub (ix+A_SX)
    ld l,a
    ld h,0
    jr nc,.p
    dec h
.p:
    call arm_scale
    ld (ix+A_DX),l
    ld (ix+A_DX+1),h
    ld a,140
    sub (ix+A_SY)
    ld l,a
    ld h,0
    call arm_scale
    ld (ix+A_DY),l
    ld (ix+A_DY+1),h
    ld a,(ix+A_STEPS)
    ld (ix+A_TIMER),a
    ld (ix+A_PROG),0
    ld (ix+A_STATE),2
    ret
.ext:
    call arm_step
    inc (ix+A_PROG)
    dec (ix+A_TIMER)
    jr nz,.touch
    ld (ix+A_STATE),3
    ld (ix+A_TIMER),24
    ld (ix+A_HOT),1
    ld a,SFX_STOMP
    call sfx_play
    jr .touch
.hold:
    dec (ix+A_TIMER)
    jr nz,.touch
    ld (ix+A_STATE),4
    ld (ix+A_HOT),0
.touch:
    ld a,(pdead)
    or a
    ret nz
    call wong_box_a
    ld a,(ix+A_X+1)
    add a,2
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    ld (ov_bx),hl
    ld a,12
    ld (ov_bw),a
    ld (ov_bh),a
    ld a,(ix+A_Y+1)
    add a,2
    ld (ov_by),a
    call overlap
    ret nc
    jp player_hurt

arm_scale:
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,(ix+A_STEPS)
    cp 32
    ret z
    add hl,hl
    ret

arm_step:
    ld l,(ix+A_X)
    ld h,(ix+A_X+1)
    ld e,(ix+A_DX)
    ld d,(ix+A_DX+1)
    add hl,de
    ld (ix+A_X),l
    ld (ix+A_X+1),h
    ld l,(ix+A_Y)
    ld h,(ix+A_Y+1)
    ld e,(ix+A_DY)
    ld d,(ix+A_DY+1)
    add hl,de
    ld (ix+A_Y),l
    ld (ix+A_Y+1),h
    ret

arm_step_back:
    ld l,(ix+A_X)
    ld h,(ix+A_X+1)
    ld e,(ix+A_DX)
    ld d,(ix+A_DX+1)
    or a
    sbc hl,de
    ld (ix+A_X),l
    ld (ix+A_X+1),h
    ld l,(ix+A_Y)
    ld h,(ix+A_Y+1)
    ld e,(ix+A_DY)
    ld d,(ix+A_DY+1)
    or a
    sbc hl,de
    ld (ix+A_Y),l
    ld (ix+A_Y+1),h
    ret

; ------------------------------------------------------------------ impactos
; boss_bullet: caja A = bala del jugador. Carry si la bala se consume.
boss_bullet:
    ; nodos
    ld a,(nodes_left)
    or a
    jr z,.core
    ld a,(LV_NNODES)
    ld b,a
    ld c,0
.nl:
    push bc
    ld a,c
    call node_box
    jr nc,.nn
    ld hl,node_hp
    ld e,c
    ld d,0
    add hl,de
    ld a,(hl)
    or a
    jr z,.nn
    call overlap
    jr nc,.nn
    pop bc
    jp node_hit
.nn:
    pop bc
    inc c
    djnz .nl
.core:
    call core_sx
    add a,2
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    ld (ov_bx),hl
    ld a,12
    ld (ov_bw),a
    ld (ov_bh),a
    call core_sy
    add a,2
    ld (ov_by),a
    call overlap
    jr nc,.arms
    ld a,(core_open)
    or a
    jr z,.ping
    call boss_damage
    scf
    ret
.ping:
    ld a,SFX_PING
    call sfx_play
    scf
    ret
.arms:
    push ix
    ld ix,arm_base
    call arm_shot
    jr c,.hit
    ld ix,arm_base+ARM_SZ
    call arm_shot
.hit:
    pop ix
    ret

; node_box: A = nodo -> caja B; carry (siempre)
node_box:
    ld l,a
    add a,a
    add a,a
    add a,l
    add a,a             ; *10
    ld l,a
    ld h,0
    ld de,LV_NODES
    add hl,de
    ld a,(hl)
    sub ARENA_COL
    add a,a
    add a,a
    add a,a
    add a,2
    push hl
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    ld (ov_bx),hl
    pop hl
    inc hl
    ld a,(hl)
    add a,a
    add a,a
    add a,a
    add a,18
    ld (ov_by),a
    ld a,12
    ld (ov_bw),a
    ld (ov_bh),a
    scf
    ret

node_hit:           ; C = nodo
    ld hl,node_hp
    ld e,c
    ld d,0
    add hl,de
    dec (hl)
    push af
    call boss_damage
    pop af
    scf
    ret nz
    ; nodo destruido
    ld a,SFX_EXPLODE
    call sfx_play
    ld a,c
    ld l,a
    add a,a
    add a,a
    add a,l
    add a,a
    ld l,a
    ld h,0
    ld de,LV_NODES
    add hl,de
    ld a,(hl)
    sub ARENA_COL
    ld d,a
    inc hl
    ld a,(hl)
    add a,2
    ld e,a
    ld bc,5
    add hl,bc           ; tiles de nodo muerto (+6)
    call patch4
    ld hl,nodes_left
    dec (hl)
    scf
    ret nz
    ; todos los nodos caidos: el ojo queda expuesto
    ld a,1
    ld (core_open),a
    call core_patch_open
    ld a,2
    ld (core_open),a
    ld hl,pat5b
    ld (pat_base),hl
    ld (pat_ptr),hl
    ld hl,msg_eye
    call show_msg
    scf
    ret

msg_eye: db "¡EL OJO CENTRAL ESTÁ EXPUESTO!",0

boss_damage:
    ld a,(boss_hp)
    or a
    ret z
    dec a
    ld (boss_hp),a
    ld a,1
    ld (boss_bar_dirty),a
    ld a,SFX_BOSSHIT
    call sfx_play
    ld a,6
    ld (boss_flash),a
    ld a,$3F
    call set_pal8
    ld de,$0005
    call add_score
    ld a,(boss_hp)
    or a
    ret nz
    jp boss_die

arm_shot:
    ld a,(ix+A_STATE)
    cp 2
    jr z,.c
    cp 3
    jr z,.c
    or a
    ret
.c:
    ld a,(ix+A_X+1)
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    ld (ov_bx),hl
    ld a,16
    ld (ov_bw),a
    ld (ov_bh),a
    ld a,(ix+A_Y+1)
    ld (ov_by),a
    call overlap
    ret nc
    ld (ix+A_STATE),4
    ld (ix+A_HOT),0
    ld a,SFX_PING
    call sfx_play
    ld de,$0001
    call add_score
    scf
    ret

boss_die:
    ld a,3
    ld (boss_state),a
    ld hl,160
    ld (boss_timer),hl
    xor a
    ld (boss_hp),a
    ld (core_open),a
    ld hl,LV_CORE_C
    call core_patch
    ld a,4
    ld (arm_base+A_STATE),a
    ld (arm_base+ARM_SZ+A_STATE),a
    ld a,(arm_base+A_PROG)
    or a
    jr nz,.l
    ld (arm_base+A_STATE),a
.l:
    ld a,(arm_base+ARM_SZ+A_PROG)
    or a
    jr nz,.r
    ld (arm_base+ARM_SZ+A_STATE),a
.r:
    ; borrar proyectiles enemigos
    ld hl,eb_base
    ld b,EB_N
.e:
    ld (hl),0
    ld de,EB_SZ
    add hl,de
    djnz .e
    call snd_stop
    ld a,SFX_EXPLODE
    call sfx_play
    ld de,$1000
    jp add_score

boss_dying:
    ld ix,arm_base
    call arm_update
    ld ix,arm_base+ARM_SZ
    call arm_update
    ld hl,(boss_timer)
    dec hl
    ld (boss_timer),hl
    ld a,l
    cp 60
    jr nz,.nd
    ld a,h
    or a
    jr nz,.nd
    xor a
    call set_pal8
.nd:
    ld a,h
    or l
    jr z,.end
    ld a,l
    and 7
    ret nz
    call ent_free
    ret nc
    call rand
    and 127
    add a,64
    ld l,a
    ld h,0
    ld de,(camx)
    add hl,de
    ld (iy+E_XL),l
    ld (iy+E_XH),h
    call rand
    and 63
    add a,24
    ld (iy+E_Y),a
    ld (iy+E_TYPE),ET_EXPL
    ld (iy+E_TIMER),16
    ld (iy+E_SPAWN),$FF
    ld (iy+E_A),0
    ld (iy+E_B),0
    ld a,(boss_timer)
    and 8
    ret nz
    ld a,SFX_EXPLODE
    jp sfx_play
.end:
    ld a,4
    ld (boss_state),a
    ld a,ST_CLEAR
    jp set_state

; ------------------------------------------------------------------ dibujo (brazos)
boss_draw:
    ld a,(boss_state)
    or a
    ret z
    cp 4
    ret z
    ld a,(boss_type)
    or a
    ret nz
    ld ix,arm_base
    call arm_draw
    ld ix,arm_base+ARM_SZ
    jp arm_draw

arm_draw:
    ld a,(ix+A_STATE)
    cp 1
    jr nz,.nw
    ld a,(frame_lo)
    and 4
    ld c,S_CLAWHOT
    jr z,.cl
.nw:
    ld c,S_CLAW
    ld a,(ix+A_HOT)
    or a
    jr z,.cl
    ld c,S_CLAWHOT
.cl:
    ld l,(ix+A_X+1)
    ld h,0
    ld d,(ix+A_Y+1)
    call put16
    ld a,(ix+A_STATE)
    or a
    ret z
    cp 6
    ret z
    ld a,(ix+A_X+1)
    sub (ix+A_SX)
    rra
    sra a
    ld (tmp1),a
    ld a,(ix+A_Y+1)
    sub (ix+A_SY)
    srl a
    srl a
    ld (tmp2),a
    ld a,(ix+A_SX)
    add a,4
    ld e,a
    ld a,(ix+A_SY)
    add a,4
    ld d,a
    ld b,3
.ch:
    ld a,(tmp1)
    add a,e
    ld e,a
    ld a,(tmp2)
    add a,d
    ld d,a
    push bc
    push de
    ld l,e
    ld h,0
    ld c,S_CHAIN
    call put8
    pop de
    pop bc
    djnz .ch
    ret
