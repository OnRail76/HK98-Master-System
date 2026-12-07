; ram.inc - mapa de RAM de HONG KONG 98 (C000-DFFF). Pila en DFF0 hacia abajo.

; ---- puertos y VRAM
VDP_DATA    equ $BE
VDP_CTRL    equ $BF
PSG_PORT    equ $7F
JOY_PORT    equ $DC
VRAM_NT     equ $3800
VRAM_SAT    equ $3F00
VRAM_SPR    equ $2000

; ---- bits del mando
J_UP        equ 0
J_DOWN      equ 1
J_LEFT      equ 2
J_RIGHT     equ 3
J_B1        equ 4
J_B2        equ 5

; ---- estados del juego
ST_TITLE    equ 0
ST_INTRO    equ 1
ST_CARD     equ 2
ST_PLAY     equ 3
ST_OVER     equ 4
ST_CLEAR    equ 5
ST_END      equ 6

; ---- sistema
vbl_flag        equ $C000
frame_lo        equ $C001
frame_hi        equ $C002
joy             equ $C003
joy_prev        equ $C004
joy_new         equ $C005
game_state      equ $C006
nmi_flag        equ $C007
paused          equ $C008
rnd_seed        equ $C009   ; 2 bytes
state_timer     equ $C00B   ; 2 bytes
font_ofs        equ $C00D   ; 2 bytes (desplazamiento de tile de la fuente)
text_attr       equ $C00F
spr_n           equ $C010
spr_rot         equ $C011
scroll_x        equ $C012   ; valor para el registro 8 en el proximo VBlank
pal_dirty       equ $C013
vbl_mode        equ $C014   ; 0 = solo sprites, 1 = juego completo
cheat           equ $C015
difficulty      equ $C016   ; 0 normal, 1 dificil, 2 pesadilla
cheat_step      equ $C017
hiscore         equ $C018   ; 3 bytes BCD (puntos/10)
blink           equ $C01B
menu_dirty      equ $C01C
spr_tile_tmp    equ $C01D
p16_x           equ $C01E   ; 2 bytes
p16_t           equ $C1F0

sat_y           equ $C020   ; 64
sat_xn          equ $C060   ; 128
pal_buf         equ $C0E0   ; 32

; ---- cola de VBlank
col_pending     equ $C100   ; 0 = nada; si no, numero de columna de nametable + 1
col_buf         equ $C101   ; 22 tiles
patch_n         equ $C118
patch_q         equ $C119   ; 32 entradas x 3 bytes (direccion VRAM, tile)
wong_upload     equ $C180   ; 2 bytes: puntero a 192 bytes (0 = nada)
hud_dirty       equ $C182   ; bits: 0 vidas 1 salud 2 canal 3 reles 4 puntos 5 mensaje
msg_ptr         equ $C183   ; 2 bytes
msg_timer       equ $C185   ; 2 bytes
boss_bar_dirty  equ $C187

; ---- partida
score           equ $C190   ; 3 bytes BCD (puntos/10), byte alto primero
lives           equ $C193
hp              equ $C194
hp_max          equ $C195
channel         equ $C196   ; 1..3
relay_flags     equ $C197
relay_count     equ $C198
checkpoint      equ $C199
continues       equ $C19A
level_frames    equ $C19B   ; 2 bytes
level_secs      equ $C19D   ; 2 bytes
hint_next       equ $C19F
gate_open       equ $C1A0
arena_lock      equ $C1A1
ch_cooldown     equ $C1A2

; ---- camara
camx            equ $C1B0   ; 2 bytes
last_rcol       equ $C1B2
last_lcol       equ $C1B3

; ---- jugador
px              equ $C1C0   ; 2 bytes
py              equ $C1C2   ; 2 bytes (lo = fraccion, hi = pixel)
pvy             equ $C1C4   ; 2 bytes 8.8 con signo
pdir            equ $C1C6   ; 0 derecha, 1 izquierda
pground         equ $C1C7
pinv            equ $C1C8   ; invulnerabilidad (frames)
phurt           equ $C1C9   ; tiempo de retroceso
pshoot          equ $C1CA   ; temporizador de animacion de disparo
pauto           equ $C1CB   ; autodisparo
pcrouch         equ $C1CC
pframe          equ $C1CD   ; fotograma actual (0..2N-1)
pframe_up       equ $C1CE   ; ultimo fotograma subido
panim           equ $C1CF
pdead           equ $C1D0   ; temporizador de muerte
pshootup        equ $C1D1
pmoving         equ $C1D2
combo_t         equ $C1D3

; ---- balas del jugador: 3 x 6 bytes (activo, xl, xh, y, dx, dy)
pb_base         equ $C200
PB_N            equ 3
PB_SZ           equ 6
; ---- balas enemigas: 8 x 8 bytes (activo, xl, xh, y, vx, vy, xf, yf)
eb_base         equ $C220
EB_N            equ 8
EB_SZ           equ 8
; ---- entidades: 8 x 16 bytes
ent_base        equ $C260
ENT_N           equ 8
ENT_SZ          equ 16
E_TYPE  equ 0
E_STATE equ 1
E_XL    equ 2
E_XH    equ 3
E_Y     equ 4
E_VX    equ 5
E_VY    equ 6
E_TIMER equ 7
E_HP    equ 8
E_ANIM  equ 9
E_SPAWN equ 10
E_DIR   equ 11
E_A     equ 12
E_B     equ 13
E_XF    equ 14
E_YF    equ 15
; ---- estado de aparicion (64)
spawn_state     equ $C2E0

; ---- jefe
boss_state      equ $C320
boss_timer      equ $C321   ; 2 bytes
boss_hp         equ $C323
boss_hp_max     equ $C324
boss_phase      equ $C325
core_open       equ $C326
boss_flash      equ $C327
boss_cycle      equ $C328
; brazos: 2 x 16 bytes
arm_base        equ $C330
ARM_SZ          equ 16
A_STATE equ 0       ; 0 reposo 1 aviso 2 extender 3 mantener 4 retraer
A_TIMER equ 1
A_SX    equ 2       ; hombro (pantalla)
A_SY    equ 3
A_X     equ 4       ; garra 8.8 (lo, hi)
A_Y     equ 6       ; 8.8
A_DX    equ 8       ; paso 8.8
A_DY    equ 10
A_HOT   equ 12
A_DELAY equ 13

; ---- sonido
snd_base        equ $C380
; 4 canales x 12 bytes
SC_PTR  equ 0       ; 2
SC_LOOP equ 2       ; 2
SC_WAIT equ 4
SC_VOL  equ 5       ; volumen base
SC_DEC  equ 6       ; ritmo de decaimiento
SC_CUR  equ 7       ; volumen actual (atenuacion)
SC_CNT  equ 8
SC_PER  equ 9       ; 2
SC_ON   equ 11
SC_SZ   equ 12
snd_song        equ $C3B0
snd_playing     equ $C3B1
sfx_ptr         equ $C3B2   ; 2
sfx_ch          equ $C3B4
sfx_dur         equ $C3B5
sfx_per         equ $C3B6   ; 2
sfx_delta       equ $C3B8
sfx_vol         equ $C3B9
sfx_active      equ $C3BA
snd_mute2       equ $C3BB
snd_mute3       equ $C3BC

; ---- temporales
last_blk        equ $C1F1
probe_y         equ $C1F2
mv_dir          equ $C1F3
mv_new          equ $C1F4   ; 2
ch_old          equ $C1F6
ov_ax           equ $C3C0   ; 2  caja A (x 16 bits, ancho, y, alto)
ov_aw           equ $C3C2
ov_ay           equ $C3C3
ov_ah           equ $C3C4
ov_bx           equ $C3C5   ; 2
ov_bw           equ $C3C7
ov_by           equ $C3C8
ov_bh           equ $C3C9
tmp1            equ $C3CA
tmp2            equ $C3CB
tmp16           equ $C3CC   ; 2
ent_idx         equ $C3CE
clear_step      equ $C3CF
bonus           equ $C3D0   ; 2 (BCD puntos/10)
bonus_bcd       equ $C3D2   ; 3
txt_buf         equ $C3E0   ; 32
cur_level       equ $C1F7   ; 1..5
cur_bank        equ $C1F8
eb_type_tmp     equ $C1F9
gate_msg_t      equ $C1FA
; jefe generico
boss_type       equ $C350
atk_state       equ $C351
atk_id          equ $C352
atk_param       equ $C353
atk_count       equ $C354
pat_ptr         equ $C355   ; 2
pat_base        equ $C357   ; 2
nodes_left      equ $C359
node_hp         equ $C35A   ; 4
msg_buf         equ $C400   ; 32
final_step      equ $C420
stage_sel       equ $C421
up_count        equ $C422
sc_map          equ $C424   ; 2
sc_n            equ $C426   ; 2
