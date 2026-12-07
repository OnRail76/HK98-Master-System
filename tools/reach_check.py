"""reach_check.py - busca softlocks en el mapa: posiciones alcanzables desde el inicio
desde las que ya no se puede llegar a algun rele o a la puerta del transmisor.

Modelo de Wong: 2 columnas de ancho (12 px reales) y 3 filas de alto; salto de hasta
5 filas hacia arriba y 4 columnas en horizontal; cambio de canal libre si no queda
dentro de un muro. Una posicion (c, r) significa: Wong ocupa las columnas c y c+1 y
sus pies estan sobre la fila r.
"""
from collections import deque

C_EMPTY, C_SOLID, C_ONEWAY, C_CH2, C_CH3, C_HAZ, C_RELAY, C_GATE, C_HAZSOLID = range(9)
JUMP_UP, JUMP_DX = 5, 4


def check(cls, W, H, start_col, street, relays, gate_col):
    def solid1(c, r, ch):
        if c < 0 or c >= W or r >= H:
            return True
        if r < 0:
            return False
        k = cls[c][r]
        return k in (C_SOLID, C_HAZSOLID, C_GATE) or (k == C_CH3 and ch != 3)

    def floor1(c, r, ch):
        if c < 0 or c >= W or r >= H or r < 0:
            return False
        k = cls[c][r]
        return k in (C_SOLID, C_HAZSOLID, C_ONEWAY, C_GATE) or (k == C_CH2 and ch == 2) or (k == C_CH3 and ch != 3)

    def clear(c, r0, r1, ch):      # columnas c y c+1 libres entre filas r0..r1
        return all(not solid1(x, rr, ch) for x in (c, c + 1) for rr in range(r0, r1 + 1))

    def body(c, r, ch):
        return clear(c, r - 3, r - 1, ch)

    def floor(c, r, ch):
        return floor1(c, r, ch) or floor1(c + 1, r, ch)

    def fall(c, r, ch):
        while r < H:
            if floor(c, r, ch):
                return r if body(c, r, ch) else None
            if not clear(c, r - 2, r, ch):
                return None
            r += 1
        return None

    def moves(s):
        c, r, ch = s
        out = []
        for nch in (1, 2, 3):
            if nch != ch and body(c, r, nch):
                fr = fall(c, r, nch)
                if fr is not None:
                    out.append((c, fr, nch))
        for d in (-1, 1):
            nc = c + d
            if body(nc, r, ch):
                fr = fall(nc, r, ch)
                if fr is not None:
                    out.append((nc, fr, ch))
        for up in range(1, JUMP_UP + 1):
            if not clear(c, r - 3 - up, r - 3 - up, ch):
                break
            tr = r - up
            for dx in range(-JUMP_DX, JUMP_DX + 1):
                nc = c + dx
                if dx and floor(nc, tr, ch) and body(nc, tr, ch):
                    step = 1 if dx > 0 else -1
                    if all(clear(x, tr - 3, tr - 1, ch) for x in range(c, nc + step, step)):
                        out.append((nc, tr, ch))
        for dx in range(-JUMP_DX, JUMP_DX + 1):
            nc = c + dx
            if dx and all(body(x, r, ch) for x in range(min(c, nc), max(c, nc) + 1)):
                fr = fall(nc, r, ch)
                if fr is not None:
                    out.append((nc, fr, ch))
        return out

    start = (start_col, street, 1)
    seen = {start}
    q = deque([start])
    graph = {}
    while q:
        s = q.popleft()
        graph[s] = moves(s)
        for t in graph[s]:
            if t not in seen and t[0] < gate_col - 1:
                seen.add(t)
                q.append(t)
    rev = {}
    for s, ts in graph.items():
        for t in ts:
            rev.setdefault(t, []).append(s)

    def can_reach(targets):
        ok = set(t for t in targets if t in seen)
        q = deque(ok)
        while q:
            t = q.popleft()
            for s in rev.get(t, []):
                if s not in ok:
                    ok.add(s)
                    q.append(s)
        return ok

    problems = []
    goals = []
    for i, (x, y) in enumerate(relays):
        # Wong delante del rele (alguna de sus columnas solapa el rele), pies en la fila bajo el rele
        goals.append(('rele %d' % i, [(x + dx, y + 2, ch) for dx in (-1, 0, 1) for ch in (1, 2, 3)]))
    goals.append(('puerta', [(gate_col - 2, street, ch) for ch in (1, 2, 3)]))
    for name, tg in goals:
        ok = can_reach(tg)
        if not ok:
            problems.append((name, 'inalcanzable desde el inicio', None))
            continue
        bad = sorted(set((s[0], s[1]) for s in seen if s not in ok))
        if bad:
            problems.append((name, 'sin retorno desde %d posiciones' % len(bad), bad[:12]))
    return problems


def channel_required(cls, W, H, start_col, street, relays, gate_col, forbid):
    """Devuelve True si NO se puede llegar a todos los objetivos sin usar el canal `forbid`.
    Sirve para comprobar que los muros de estatica obligan de verdad a usar CH3."""
    import copy
    cls2 = copy.deepcopy(cls)
    for x in range(W):
        for y in range(H):
            if forbid == 3 and cls2[x][y] == C_CH3:
                cls2[x][y] = C_SOLID
            if forbid == 2 and cls2[x][y] == C_CH2:
                cls2[x][y] = C_EMPTY
    probs = check(cls2, W, H, start_col, street, relays, gate_col)
    return bool(probs)
