; sound.asm - reproductor de musica (4 canales) y efectos para el PSG SN76489

; snd_play: A = numero de cancion
snd_play:
    push ix
    ld (snd_song),a
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,music_table
    add hl,de
    ld ix,snd_base
    ld b,4
.lp:
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld (ix+SC_PTR),e
    ld (ix+SC_PTR+1),d
    ld (ix+SC_LOOP),e
    ld (ix+SC_LOOP+1),d
    ld (ix+SC_WAIT),1
    ld (ix+SC_VOL),2
    ld (ix+SC_DEC),0
    ld (ix+SC_CUR),15
    ld (ix+SC_CNT),0
    ld (ix+SC_ON),1
    ld de,SC_SZ
    add ix,de
    djnz .lp
    ld a,1
    ld (snd_playing),a
    pop ix
    ret

snd_stop:
    xor a
    ld (snd_playing),a
    ld (sfx_active),a
    ld (snd_mute2),a
    ld (snd_mute3),a
snd_silence:
    ld a,$9F
    out (PSG_PORT),a
    ld a,$BF
    out (PSG_PORT),a
    ld a,$DF
    out (PSG_PORT),a
    ld a,$FF
    out (PSG_PORT),a
    ret

sound_update:
    ld a,(snd_playing)
    or a
    jr z,.sfx
    ld ix,snd_base
    ld c,0
.ch:
    push bc
    call chan_update
    pop bc
    ld de,SC_SZ
    add ix,de
    inc c
    ld a,c
    cp 4
    jr nz,.ch
.sfx:
    jp sfx_update

; chan_update: IX = canal, C = indice 0..3
chan_update:
    ld a,(ix+SC_ON)
    or a
    ret z
    dec (ix+SC_WAIT)
    jr nz,.env
    ld l,(ix+SC_PTR)
    ld h,(ix+SC_PTR+1)
.rd:
    ld a,(hl)
    inc hl
    cp $80
    jr c,.note
    jr z,.rest
    cp $81
    jr z,.inst
    cp $82
    jr z,.mark
    cp $83
    jr z,.jump
    ld (ix+SC_ON),0
    ld (ix+SC_CUR),15
    ld a,15
    jp write_vol
.inst:
    ld a,(hl)
    inc hl
    ld b,a
    and $0F
    ld (ix+SC_VOL),a
    ld a,b
    rrca
    rrca
    rrca
    rrca
    and $0F
    ld (ix+SC_DEC),a
    jr .rd
.mark:
    ld (ix+SC_LOOP),l
    ld (ix+SC_LOOP+1),h
    jr .rd
.jump:
    ld l,(ix+SC_LOOP)
    ld h,(ix+SC_LOOP+1)
    jr .rd
.rest:
    ld a,(hl)
    inc hl
    ld (ix+SC_WAIT),a
    ld (ix+SC_PTR),l
    ld (ix+SC_PTR+1),h
    ld (ix+SC_CUR),15
    ld a,15
    jp write_vol
.note:
    ld b,a
    ld a,(hl)
    inc hl
    ld (ix+SC_WAIT),a
    ld (ix+SC_PTR),l
    ld (ix+SC_PTR+1),h
    ld a,c
    cp 3
    jr z,.drum
    ld l,b
    ld h,0
    add hl,hl
    ld de,note_periods
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld (ix+SC_PER),e
    ld (ix+SC_PER+1),d
    call write_per
    ld a,(ix+SC_VOL)
    ld (ix+SC_CUR),a
    ld (ix+SC_CNT),0
    jp write_vol
.drum:
    ld l,b
    ld h,0
    add hl,hl
    add hl,hl
    ld de,drum_table
    add hl,de
    ld a,(hl)           ; control de ruido
    inc hl
    ld (ix+SC_PER),a
    ld b,a
    ld a,(snd_mute3)
    or a
    jr nz,.dm
    ld a,b
    or $E0
    out (PSG_PORT),a
.dm:
    ld a,(hl)
    inc hl
    ld (ix+SC_CUR),a
    ld a,(hl)
    ld (ix+SC_DEC),a
    ld (ix+SC_CNT),0
    ld a,(ix+SC_CUR)
    jp write_vol
.env:
    ld a,(ix+SC_DEC)
    or a
    ret z
    inc (ix+SC_CNT)
    cp (ix+SC_CNT)
    ret nz
    ld (ix+SC_CNT),0
    ld a,(ix+SC_CUR)
    cp 15
    ret z
    inc a
    ld (ix+SC_CUR),a
    jp write_vol

; drum_table: control de ruido, volumen inicial, decaimiento, relleno
drum_table:
    db $02,0,1,0       ; bombo
    db $05,1,1,0       ; caja
    db $04,7,1,0       ; charles
    db $04,2,4,0       ; platillo

; write_vol: C = canal, A = atenuacion
write_vol:
    ld b,a
    ld a,c
    cp 2
    jr nz,.n3
    ld a,(snd_mute2)
    or a
    ret nz
    jr .go
.n3:
    cp 3
    jr nz,.go
    ld a,(snd_mute3)
    or a
    ret nz
.go:
    ld a,c
    rrca
    rrca
    rrca
    or $90
    or b
    out (PSG_PORT),a
    ret

; write_per: C = canal 0..2, DE = periodo
write_per:
    ld a,c
    cp 2
    jr nz,.go
    ld a,(snd_mute2)
    or a
    ret nz
.go:
    ld a,c
    rrca
    rrca
    rrca
    or $80
    ld b,a
    ld a,e
    and $0F
    or b
    out (PSG_PORT),a
    ld a,e
    rrca
    rrca
    rrca
    rrca
    and $0F
    ld b,a
    ld a,d
    rlca
    rlca
    rlca
    rlca
    and $30
    or b
    out (PSG_PORT),a
    ret

; sfx_play: A = efecto (1..). Conserva todos los registros.
sfx_play:
    push af
    push bc
    push de
    push hl
    push ix
    push af
    ld a,(sfx_active)
    or a
    call nz,sfx_release
    pop af
    dec a
    ld l,a
    ld h,0
    add hl,hl
    ld de,sfx_table
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld a,(de)
    inc de
    ld (sfx_ch),a
    ld (sfx_ptr),de
    xor a
    ld (sfx_dur),a
    ld a,1
    ld (sfx_active),a
    ld a,(sfx_ch)
    cp 3
    jr z,.m3
    ld a,1
    ld (snd_mute2),a
    jr .x
.m3:
    ld a,1
    ld (snd_mute3),a
.x:
    pop ix
    pop hl
    pop de
    pop bc
    pop af
    ret

sfx_update:
    ld a,(sfx_active)
    or a
    ret z
    ld a,(sfx_dur)
    or a
    jr nz,.run
    ld hl,(sfx_ptr)
    ld a,(hl)
    or a
    jp z,sfx_end
    ld (sfx_dur),a
    inc hl
    ld a,(hl)
    ld (sfx_vol),a
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld (sfx_per),de
    ld a,(hl)
    inc hl
    ld (sfx_delta),a
    ld (sfx_ptr),hl
    ld a,(sfx_ch)
    cp 3
    jr nz,.run
    ld a,e
    and 7
    or $E0
    out (PSG_PORT),a
.run:
    ld hl,sfx_dur
    dec (hl)
    ld a,(sfx_ch)
    cp 3
    jr z,.vol
    ld hl,(sfx_per)
    ld a,(sfx_delta)
    ld e,a
    rla
    sbc a,a
    ld d,a
    add hl,de
    ld (sfx_per),hl
    ld a,l
    and $0F
    or $C0
    out (PSG_PORT),a
    ld a,l
    rrca
    rrca
    rrca
    rrca
    and $0F
    ld b,a
    ld a,h
    rlca
    rlca
    rlca
    rlca
    and $30
    or b
    out (PSG_PORT),a
    ld a,(sfx_vol)
    or $D0
    out (PSG_PORT),a
    ret
.vol:
    ld a,(sfx_vol)
    or $F0
    out (PSG_PORT),a
    ret

sfx_end:
    xor a
    ld (sfx_active),a
sfx_release:
    ld a,(sfx_ch)
    cp 3
    jr z,.n
    ld a,$DF
    out (PSG_PORT),a
    xor a
    ld (snd_mute2),a
    ; restaurar periodo de la musica en el canal 2
    ld a,(snd_playing)
    or a
    ret z
    ld ix,snd_base+2*SC_SZ
    ld e,(ix+SC_PER)
    ld d,(ix+SC_PER+1)
    ld c,2
    call write_per
    ld a,(ix+SC_CUR)
    jp write_vol
.n:
    ld a,$FF
    out (PSG_PORT),a
    xor a
    ld (snd_mute3),a
    ret
