"""Gera as placas (.kicad_pcb) de face simples, roteadas no cobre de baixo (B.Cu).

Roda com o Python do KiCad (precisa de pcbnew, numpy e scipy):
    python3.12 gen_pcb.py [base|ihm]

- Posicao dos componentes: placement.py
- Conexoes: design.py (a mesma fonte do esquematico)
- Roteador proprio: A* em grade com regras de largura/isolacao por rede.
  Quando nao ha caminho, usa jumper de fio (componente W*) pelo lado de cima.
- Contorno da placa: o menor retangulo que contem os componentes.
"""
import heapq
import math
import os
import sys

import numpy as np
import pcbnew
from scipy import ndimage

from design import BOARDS
from placement import PLACEMENT

AQUI = os.path.dirname(os.path.abspath(__file__))
HW = os.path.join(AQUI, "..")
FPDIR = "/usr/share/kicad/footprints"

RES = 0.1          # resolucao do raster de cobre (mm)
G = 0.3175         # passo da grade de roteamento (mm) = 2,54 / 8
CLR = 0.4          # isolacao entre cobres de redes diferentes (mm)
EDGE = 0.8         # cobre ate a borda (mm)
MARGEM = 1.0       # folga entre componentes e a borda (mm)
ORIGEM = (50.0, 50.0)  # posicao da placa na folha do KiCad (mm)
JUMP_LEN = [8, 12, 16, 20, 24, 32, 40, 48]   # comprimentos de jumper em passos de grade (2,54..15,24 mm)
JUMP_COST = 60.0
JUMPER_PAD, JUMPER_DRILL = 2.0, 0.9
JUMPER_FIO = 0.6
TURN_COST = 0.6

LARGURA = {
    "base": {"VBAT_BMS": 2.5, "VBAT_F": 2.5, "VBAT_SW": 1.5, "SOLAR_CHG": 2.0, "USB_CHG": 2.0,
             "GND": 1.5, "+12V": 1.5, "LED_Q-": 1.5, "LED_F-": 1.5, "+3V3": 1.0},
    "ihm": {"+3V3": 1.0, "GND": 1.0, "GND_D": 1.0},
}
SINAL = 0.8

# Malha (plano) de GND no cobre: a rede nao e roteada antes; vira o preenchimento
MALHA = {"base": "GND", "ihm": "GND"}
MALHA_CLR = 0.5      # isolacao entre a malha e as outras redes (mm) = largura do corte da fresa
MALHA_MIN = 0.5      # largura minima de cobre da malha (evita lascas finas)
TERMICO_GAP, TERMICO_RAIO = 0.5, 0.8


def mm(v):
    return pcbnew.FromMM(v)


def vec(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


class Placa:
    def __init__(self, design):
        self.d = design
        self.nome = design["name"]
        self.board = pcbnew.BOARD()
        self.nets = {}
        self.larg = LARGURA.get(self.nome, {})
        self.njump = 0
        self.malha_net = MALHA.get(self.nome) if os.environ.get("MALHA", "1") != "0" else None
        self.zona = None

    # ------------------------------------------------------- montagem ---
    def net(self, nome):
        if nome not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.board, nome)
            self.board.Add(n)
            self.nets[nome] = n
        return self.nets[nome]

    def monta(self):
        place = PLACEMENT[self.nome]
        faltando = {c["ref"] for c in self.d["comps"]} - set(place)
        assert not faltando, f"sem posicao: {sorted(faltando)}"
        for c in self.d["comps"]:
            lib, nome = c["fp"].split(":")
            path = os.path.join(HW, "lib", "luminaria.pretty") if lib == "luminaria" else \
                os.path.join(FPDIR, lib + ".pretty")
            fp = pcbnew.FootprintLoad(path, nome)
            fp.SetFPID(pcbnew.LIB_ID(lib, nome))
            fp.SetReference(c["ref"])
            fp.SetValue(c["val"])
            self.board.Add(fp)
            x, y, rot = place[c["ref"]]
            fp.SetPosition(vec(ORIGEM[0] + x, ORIGEM[1] + y))
            fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
            fp.Value().SetVisible(False)
            for pad in fp.Pads():
                n = c["pins"].get(pad.GetNumber())
                if n:
                    pad.SetNet(self.net(n))

    def corpos(self):
        """Retangulos (x0,y0,x1,y1) do courtyard de cada componente, em mm."""
        out = {}
        for fp in self.board.GetFootprints():
            xs, ys = [], []
            for g in fp.GraphicalItems():
                if g.GetLayer() == pcbnew.F_CrtYd:
                    bb = g.GetBoundingBox()
                    xs += [bb.GetX(), bb.GetRight()]
                    ys += [bb.GetY(), bb.GetBottom()]
            if not xs:
                bb = fp.GetBoundingBox(False, False)
                xs, ys = [bb.GetX(), bb.GetRight()], [bb.GetY(), bb.GetBottom()]
            out[fp.GetReference()] = tuple(pcbnew.ToMM(v) for v in (min(xs), min(ys), max(xs), max(ys)))
        return out

    def verifica_sobreposicao(self):
        cy = self.corpos()
        refs = sorted(cy)
        problemas = []
        for i, a in enumerate(refs):
            for b in refs[i + 1:]:
                A, B = cy[a], cy[b]
                if A[0] < B[2] - 0.05 and B[0] < A[2] - 0.05 and A[1] < B[3] - 0.05 and B[1] < A[3] - 0.05:
                    problemas.append((a, b))
        return problemas

    def contorno(self):
        cy = self.corpos()
        x0 = min(v[0] for v in cy.values()) - MARGEM
        y0 = min(v[1] for v in cy.values()) - MARGEM
        x1 = max(v[2] for v in cy.values()) + MARGEM
        y1 = max(v[3] for v in cy.values()) + MARGEM
        self.bx = (x0, y0, x1, y1)
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4):
            s = pcbnew.PCB_SHAPE(self.board)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(vec(*pts[i]))
            s.SetEnd(vec(*pts[(i + 1) % 4]))
            s.SetLayer(pcbnew.Edge_Cuts)
            s.SetWidth(mm(0.1))
            self.board.Add(s)

    # --------------------------------------------------------- raster ---
    def prepara_raster(self):
        x0, y0, x1, y1 = self.bx
        # a grade de roteamento comeca num multiplo de 1,27 mm (os pads caem na grade)
        self.gx0 = math.floor((x0 - ORIGEM[0]) / 1.27) * 1.27 + ORIGEM[0]
        self.gy0 = math.floor((y0 - ORIGEM[1]) / 1.27) * 1.27 + ORIGEM[1]
        self.W = int(math.ceil((x1 - self.gx0) / RES)) + 1
        self.H = int(math.ceil((y1 - self.gy0) / RES)) + 1
        self.cobre = np.full((self.H, self.W), -1, np.int32)   # -1 livre, -2 sem rede, >=0 id da rede
        self.netid = {n: i for i, n in enumerate(sorted(self.nets))}
        self.netnome = {i: n for n, i in self.netid.items()}
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        self.X = self.gx0 + xx * RES
        self.Y = self.gy0 + yy * RES
        # distancia ate a borda
        self.dborda = np.minimum.reduce([self.X - x0, x1 - self.X, self.Y - y0, y1 - self.Y])
        self.pads = []   # (rede, cx, cy, forma, sx, sy)
        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                self.pinta_pad(pad)
        self.pads_top = self.cobre.copy()
        self.GW = int((x1 - self.gx0) / G)
        self.GH = int((y1 - self.gy0) / G)
        gi, gj = np.mgrid[0:self.GH, 0:self.GW]
        self.node_r = np.clip(np.round(gi * G / RES).astype(int), 0, self.H - 1)
        self.node_c = np.clip(np.round(gj * G / RES).astype(int), 0, self.W - 1)
        # area sob componentes (jumpers nao podem furar ali)
        self.corpo = np.zeros((self.GH, self.GW), bool)
        for x0c, y0c, x1c, y1c in self.corpos().values():
            j0, j1 = int((x0c - self.gx0) / G) - 1, int((x1c - self.gx0) / G) + 2
            i0, i1 = int((y0c - self.gy0) / G) - 1, int((y1c - self.gy0) / G) + 2
            self.corpo[max(i0, 0):i1, max(j0, 0):j1] = True

    def janela(self, cx, cy, r):
        c0 = max(int((cx - r - self.gx0) / RES) - 1, 0)
        c1 = min(int((cx + r - self.gx0) / RES) + 2, self.W)
        r0 = max(int((cy - r - self.gy0) / RES) - 1, 0)
        r1 = min(int((cy + r - self.gy0) / RES) + 2, self.H)
        return slice(r0, r1), slice(c0, c1)

    def pinta_pad(self, pad):
        p = pad.GetPosition()
        cx, cy = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
        sx, sy = pcbnew.ToMM(pad.GetSize().x), pcbnew.ToMM(pad.GetSize().y)
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            sx = sy = max(pcbnew.ToMM(pad.GetDrillSize().x), sx)
        ang = round(pad.GetOrientation().AsDegrees()) % 180
        if ang == 90:
            sx, sy = sy, sx
        forma = pad.GetShape()
        nid = self.netid.get(pad.GetNetname(), -2) if pad.GetNetname() else -2
        rs, cs = self.janela(cx, cy, max(sx, sy) / 2 + 0.2)
        dx, dy = self.X[rs, cs] - cx, self.Y[rs, cs] - cy
        if forma == pcbnew.PAD_SHAPE_CIRCLE:
            m = dx ** 2 + dy ** 2 <= (sx / 2) ** 2
        elif forma == pcbnew.PAD_SHAPE_OVAL:
            if sx >= sy:
                h = (sx - sy) / 2
                m = (np.maximum(np.abs(dx) - h, 0)) ** 2 + dy ** 2 <= (sy / 2) ** 2
            else:
                h = (sy - sx) / 2
                m = dx ** 2 + (np.maximum(np.abs(dy) - h, 0)) ** 2 <= (sx / 2) ** 2
        else:
            m = (np.abs(dx) <= sx / 2) & (np.abs(dy) <= sy / 2)
        self.cobre[rs, cs][m] = nid
        if nid >= 0:
            self.pads.append((nid, cx, cy, sx, sy, pad))

    def pinta_trilha(self, nid, x1, y1, x2, y2, w):
        r = w / 2
        rs, cs = self.janela(min(x1, x2) + abs(x2 - x1) / 2, min(y1, y2) + abs(y2 - y1) / 2,
                             max(abs(x2 - x1), abs(y2 - y1)) / 2 + r + 0.2)
        px, py = self.X[rs, cs], self.Y[rs, cs]
        vx, vy = x2 - x1, y2 - y1
        L2 = vx * vx + vy * vy
        t = np.clip(((px - x1) * vx + (py - y1) * vy) / L2, 0, 1) if L2 > 0 else 0
        d2 = (px - x1 - t * vx) ** 2 + (py - y1 - t * vy) ** 2
        m = d2 <= r * r
        sub = self.cobre[rs, cs]
        sub[m & (sub == -1)] = nid

    def pinta_disco(self, nid, cx, cy, d):
        rs, cs = self.janela(cx, cy, d / 2 + 0.2)
        m = (self.X[rs, cs] - cx) ** 2 + (self.Y[rs, cs] - cy) ** 2 <= (d / 2) ** 2
        self.cobre[rs, cs][m] = nid

    # ------------------------------------------------------- roteador ---
    def no_xy(self, i, j):
        return self.gx0 + j * G, self.gy0 + i * G

    def mascaras(self, nid, w):
        outro = (self.cobre != nid) & (self.cobre != -1)
        dist = ndimage.distance_transform_edt(~outro) * RES
        dn = dist[self.node_r, self.node_c]
        db = self.dborda[self.node_r, self.node_c]
        livre = (dn >= w / 2 + CLR) & (db >= w / 2 + EDGE)
        outro_top = (self.pads_top != nid) & (self.pads_top != -1)
        dt = ndimage.distance_transform_edt(~outro_top) * RES
        dtn = dt[self.node_r, self.node_c]
        self.topfree = dtn >= JUMPER_FIO / 2 + CLR
        jok = (livre & (dn >= JUMPER_PAD / 2 + CLR) & (db >= JUMPER_PAD / 2 + EDGE) & ~self.corpo
               & (dtn >= JUMPER_PAD / 2 + CLR))
        return livre, jok

    def nos_da_rede(self, nid, livre):
        """Nos da grade sobre cobre da propria rede (pads e trilhas)."""
        proprio = self.cobre[self.node_r, self.node_c] == nid
        return proprio & livre

    def nos_do_pad(self, pad, livre):
        nid, cx, cy, sx, sy, _ = pad
        j0, j1 = int((cx - sx / 2 - self.gx0) / G), int((cx + sx / 2 - self.gx0) / G) + 1
        i0, i1 = int((cy - sy / 2 - self.gy0) / G), int((cy + sy / 2 - self.gy0) / G) + 1
        out = set()
        for i in range(max(i0, 0), min(i1 + 1, self.GH)):
            for j in range(max(j0, 0), min(j1 + 1, self.GW)):
                x, y = self.no_xy(i, j)
                if abs(x - cx) <= sx / 2 - 0.25 and abs(y - cy) <= sy / 2 - 0.25 and livre[i, j]:
                    out.add((i, j))
        if not out:  # pad pequeno: usa o no mais proximo do centro
            i, j = round((cy - self.gy0) / G), round((cx - self.gx0) / G)
            out.add((i, j))
        return out

    def astar(self, fontes, alvo, livre, jok, tx, ty, permitir_jumper):
        DIRS = [(0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0),
                (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
        h = lambda i, j: math.hypot(self.gx0 + j * G - tx, self.gy0 + i * G - ty) / G
        g = {}
        veio = {}
        heap = []
        for (i, j) in fontes:
            g[(i, j)] = 0.0
            veio[(i, j)] = (None, -1, False)
            heapq.heappush(heap, (h(i, j), 0.0, i, j))
        exp = 0
        while heap:
            f, gc, i, j = heapq.heappop(heap)
            if gc > g.get((i, j), 1e18):
                continue
            if (i, j) in alvo:
                caminho = []
                no = (i, j)
                while no is not None:
                    pai, _, salto = veio[no]
                    caminho.append((no, salto))
                    no = pai
                return caminho[::-1]
            exp += 1
            if exp > 400000:
                return None
            _, dprev, _ = veio[(i, j)]
            for k, (di, dj, c) in enumerate(DIRS):
                ni, nj = i + di, j + dj
                if not (0 <= ni < self.GH and 0 <= nj < self.GW) or not livre[ni, nj]:
                    continue
                if di and dj and not (livre[i, nj] and livre[ni, j]):
                    continue
                nc = gc + c + (TURN_COST if dprev not in (-1, k) else 0.0)
                if nc < g.get((ni, nj), 1e18):
                    g[(ni, nj)] = nc
                    veio[(ni, nj)] = ((i, j), k, False)
                    heapq.heappush(heap, (nc + h(ni, nj), nc, ni, nj))
            if permitir_jumper and jok[i, j]:
                for di, dj in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    for L in JUMP_LEN:
                        ni, nj = i + di * L, j + dj * L
                        if not (0 <= ni < self.GH and 0 <= nj < self.GW) or not jok[ni, nj]:
                            continue
                        if not all(self.topfree[i + di * k, j + dj * k] for k in range(1, L)):
                            continue
                        nc = gc + JUMP_COST / G + L
                        if nc < g.get((ni, nj), 1e18):
                            g[(ni, nj)] = nc
                            veio[(ni, nj)] = ((i, j), -1, True)
                            heapq.heappush(heap, (nc + h(ni, nj), nc, ni, nj))
        return None

    def simplifica(self, pts):
        if len(pts) <= 2:
            return pts
        out = [pts[0]]
        for k in range(1, len(pts) - 1):
            a, b, c = out[-1], pts[k], pts[k + 1]
            d1 = (b[0] - a[0], b[1] - a[1])
            d2 = (c[0] - b[0], c[1] - b[1])
            if d1[0] * d2[1] - d1[1] * d2[0] != 0:
                out.append(b)
        out.append(pts[-1])
        return out

    def adiciona_trilhas(self, nid, nos, w):
        pts = self.simplifica(nos)
        for a, b in zip(pts, pts[1:]):
            x1, y1 = self.no_xy(*a)
            x2, y2 = self.no_xy(*b)
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(vec(x1, y1))
            t.SetEnd(vec(x2, y2))
            t.SetWidth(mm(w))
            t.SetLayer(pcbnew.B_Cu)
            t.SetNet(self.nets[self.netnome[nid]])
            self.board.Add(t)
            self.trilhas.append(t)
            self.pinta_trilha(nid, x1, y1, x2, y2, w)
        if len(pts) == 1:
            x, y = self.no_xy(*pts[0])
            self.pinta_disco(nid, x, y, w)

    def adiciona_jumper(self, nid, a, b):
        """Jumper de fio: dois furos (vias) ligados por trilha em F.Cu (o fio, por cima)."""
        self.njump += 1
        xa, ya = self.no_xy(*a)
        xb, yb = self.no_xy(*b)
        net = self.nets[self.netnome[nid]]
        objs = []
        for x, y in ((xa, ya), (xb, yb)):
            v = pcbnew.PCB_VIA(self.board)
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetPosition(vec(x, y))
            v.SetWidth(mm(JUMPER_PAD))
            v.SetDrill(mm(JUMPER_DRILL))
            v.SetNet(net)
            self.board.Add(v)
            objs.append(v)
            self.pinta_disco(nid, x, y, JUMPER_PAD)
            rs, cs = self.janela(x, y, JUMPER_PAD / 2 + 0.2)
            m = (self.X[rs, cs] - x) ** 2 + (self.Y[rs, cs] - y) ** 2 <= (JUMPER_PAD / 2) ** 2
            self.pads_top[rs, cs][m] = nid
        # o fio tambem ocupa o lado de cima: outro jumper nao pode furar nem cruzar ali
        cobre, self.cobre = self.cobre, self.pads_top
        self.pinta_trilha(nid, xa, ya, xb, yb, JUMPER_FIO)
        self.cobre = cobre
        t = pcbnew.PCB_TRACK(self.board)
        t.SetStart(vec(xa, ya))
        t.SetEnd(vec(xb, yb))
        t.SetWidth(mm(JUMPER_FIO))
        t.SetLayer(pcbnew.F_Cu)
        t.SetNet(net)
        self.board.Add(t)
        objs.append(t)
        txt = pcbnew.PCB_TEXT(self.board)
        txt.SetText(f"W{self.njump}")
        txt.SetLayer(pcbnew.F_SilkS)
        txt.SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
        txt.SetTextThickness(mm(0.15))
        horiz = abs(yb - ya) < 1e-6
        txt.SetPosition(vec((xa + xb) / 2 + (0 if horiz else 1.3), (ya + yb) / 2 - (1.3 if horiz else 0)))
        if not horiz:
            txt.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
        self.board.Add(txt)
        objs.append(txt)
        self.jumpers.append((nid, (xa, ya), (xb, yb), objs))

    def ordem_pads(self, pads):
        """Prim: comeca pelo pad mais 'central' e vai ligando o mais proximo da arvore."""
        cx = sum(p[1] for p in pads) / len(pads)
        cy = sum(p[2] for p in pads) / len(pads)
        rest = sorted(pads, key=lambda p: (p[1] - cx) ** 2 + (p[2] - cy) ** 2)
        arvore = [rest.pop(0)]
        ordem = []
        while rest:
            melhor = min(rest, key=lambda p: min((p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 for q in arvore))
            rest.remove(melhor)
            arvore.append(melhor)
            ordem.append(melhor)
        return arvore[0], ordem

    def roteia_rede(self, nome, permitir_jumper):
        nid = self.netid[nome]
        w = self.larg.get(nome, SINAL)
        pads = [p for p in self.pads if p[0] == nid]
        if len(pads) < 2:
            return True
        _, ordem = self.ordem_pads(pads)
        for alvo_pad in ordem:
            livre, jok = self.mascaras(nid, w)
            # o proprio pad de destino ja esta conectado? (pode ter sido tocado por trilha anterior)
            alvo = self.nos_do_pad(alvo_pad, livre | (self.cobre[self.node_r, self.node_c] == nid))
            fontes_m = self.nos_da_rede(nid, livre)
            # fontes: nos sobre o cobre ja ligado a arvore da rede
            fontes = self.filtra_arvore(nid, {(int(i), int(j)) for i, j in zip(*np.nonzero(fontes_m))}, alvo_pad)
            if self.pad_na_arvore(nid, alvo_pad):
                continue
            fontes -= alvo
            if not fontes:
                return False
            caminho = self.astar(fontes, alvo, livre, jok, alvo_pad[1], alvo_pad[2], permitir_jumper)
            if caminho is None:
                return False
            trecho = []
            for no, salto in caminho:
                if salto:
                    self.adiciona_trilhas(nid, trecho, w)
                    self.adiciona_jumper(nid, trecho[-1], no)
                    trecho = [no]
                else:
                    trecho.append(no)
            self.adiciona_trilhas(nid, trecho, w)
        return True

    def filtra_arvore(self, nid, fontes, alvo_pad):
        """Mantem so os nos sobre o pedaco de cobre que ja contem o primeiro pad roteado."""
        m = self.cobre == nid
        lab, _ = ndimage.label(m)
        # o rotulo da arvore e o do pad "raiz" (o primeiro da lista de pads conectados)
        raiz = self.raiz.get(nid)
        if raiz is None:
            return fontes
        rr, rc = int((raiz[1] - self.gy0) / RES), int((raiz[0] - self.gx0) / RES)
        alvo_lab = lab[rr, rc]
        # jumpers ligam pedacos separados: junta os rotulos que tocam o mesmo jumper
        labs = {alvo_lab}
        mudou = True
        while mudou:
            mudou = False
            for jn, pa, pb, _ in self.jumpers:
                if jn != nid:
                    continue
                ls = [lab[int((y - self.gy0) / RES), int((x - self.gx0) / RES)] for x, y in (pa, pb)]
                if any(l in labs for l in ls) and not all(l in labs for l in ls):
                    labs.update(ls)
                    mudou = True
        return {(i, j) for (i, j) in fontes if lab[self.node_r[i, j], self.node_c[i, j]] in labs}

    def pad_na_arvore(self, nid, pad):
        _, cx, cy, _, _, _ = pad
        return bool(self.filtra_arvore(nid, {(round((cy - self.gy0) / G), round((cx - self.gx0) / G))}, pad))

    def limpa_rotas(self):
        for t in self.trilhas:
            self.board.Remove(t)
        for _, _, _, objs in self.jumpers:
            for o in objs:
                self.board.Remove(o)
        self.trilhas, self.jumpers = [], []
        self.njump = 0
        self.prepara_raster()

    def roteia(self, ordem_inicial=None, tentativas=6):
        nets = [n for n in self.netid if sum(1 for p in self.pads if p[0] == self.netid[n]) >= 2
                and n != self.malha_net]
        ordem_inicial = [n for n in ordem_inicial or [] if n != self.malha_net] or None
        if ordem_inicial is None:
            def extensao(n):
                ps = [p for p in self.pads if p[0] == self.netid[n]]
                return (max(p[1] for p in ps) - min(p[1] for p in ps)) + (max(p[2] for p in ps) - min(p[2] for p in ps))
            ordem_inicial = sorted(nets, key=extensao)
        ordem = list(ordem_inicial)
        melhor = None
        self.trilhas, self.jumpers = [], []
        for t in range(tentativas):
            if t:
                self.limpa_rotas()
            self.raiz = {}
            for n in ordem:
                nid = self.netid[n]
                ps = [p for p in self.pads if p[0] == nid]
                raiz, _ = self.ordem_pads(ps)
                self.raiz[nid] = (raiz[1], raiz[2])
            falhas = [n for n in ordem if not self.roteia_rede(n, permitir_jumper=True)]
            print(f"  tentativa {t + 1}: {len(falhas)} redes sem rota, {self.njump} jumpers", falhas)
            if not falhas:
                return True
            ordem = falhas + [n for n in ordem if n not in falhas]
        return False

    # ---------------------------------------------------------- malha ---
    def enche_malha(self):
        if self.zona is None:
            x0, y0, x1, y1 = self.bx
            z = pcbnew.ZONE(self.board)
            z.SetLayer(pcbnew.B_Cu)
            z.SetNetCode(self.nets[self.malha_net].GetNetCode())
            ol = z.Outline()
            ol.NewOutline()
            for x, y in ((x0 + EDGE, y0 + EDGE), (x1 - EDGE, y0 + EDGE), (x1 - EDGE, y1 - EDGE), (x0 + EDGE, y1 - EDGE)):
                ol.Append(mm(x), mm(y))
            z.SetLocalClearance(mm(MALHA_CLR))
            z.SetMinThickness(mm(MALHA_MIN))
            z.SetThermalReliefGap(mm(TERMICO_GAP))
            z.SetThermalReliefSpokeWidth(mm(TERMICO_RAIO))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            self.board.Add(z)
            self.zona = z
        # O preenchimento falha (segfault) numa placa criada so na memoria:
        # preenche uma copia salva em disco e usa o resultado dela.
        self.copia = enche_arquivo(self.board, self.nome)

    def pinta_malha(self):
        """Coloca o cobre da malha preenchida no raster, para o roteador enxergar."""
        from PIL import Image, ImageDraw
        img = Image.new("1", (self.W, self.H), 0)
        dr = ImageDraw.Draw(img)
        polys = self.copia.Zones()[0].GetFilledPolysList(pcbnew.B_Cu)
        conv = lambda ch: [((pcbnew.ToMM(ch.CPoint(k).x) - self.gx0) / RES, (pcbnew.ToMM(ch.CPoint(k).y) - self.gy0) / RES)
                           for k in range(ch.PointCount())]
        for i in range(polys.OutlineCount()):
            dr.polygon(conv(polys.Outline(i)), fill=1)
            for h in range(polys.HoleCount(i)):
                dr.polygon(conv(polys.Hole(i, h)), fill=0)
        m = np.array(img, bool)
        nid = self.netid[self.malha_net]
        self.cobre[m & (self.cobre == -1)] = nid

    def faz_malha(self):
        """Malha de GND + trilhas/jumpers so para os pads de GND que ficaram ilhados."""
        if not self.malha_net:
            return True
        self.enche_malha()
        self.pinta_malha()
        nid = self.netid[self.malha_net]
        ps = [p for p in self.pads if p[0] == nid]
        # raiz = pad de GND mais ligado a malha (o do maior pedaco de cobre)
        lab, _ = ndimage.label(self.cobre == nid)
        tam = np.bincount(lab.ravel())
        tam[0] = 0
        grande = int(np.argmax(tam))
        dentro = [p for p in ps if lab[int((p[2] - self.gy0) / RES), int((p[1] - self.gx0) / RES)] == grande]
        r = (dentro or ps)[0]
        self.raiz[nid] = (r[1], r[2])
        ok = self.roteia_rede(self.malha_net, permitir_jumper=True)
        if not ok:  # ligacoes que nao passam na largura cheia: tenta mais fino (a malha carrega a corrente)
            print("    malha: tentando ligacoes de GND mais finas")
            self.larg = dict(self.larg, **{self.malha_net: SINAL})
            self.enche_malha()
            self.pinta_malha()
            ok = self.roteia_rede(self.malha_net, permitir_jumper=True)
        self.enche_malha()
        return ok

    def desconectados(self):
        b = self.copia if self.zona is not None else self.board
        b.BuildConnectivity()
        return b.GetConnectivity().GetUnconnectedCount(False)

    # ---------------------------------------------------------- saida ---
    def salva(self):
        d = os.path.join(HW, self.nome)
        path = os.path.join(d, self.nome + os.environ.get("OUT_SUF", "") + ".kicad_pcb")
        ds = self.board.GetDesignSettings()
        ds.SetCopperLayerCount(2)
        pcbnew.SaveBoard(path, self.board)
        if self.zona is not None:
            b = pcbnew.LoadBoard(path)
            b.BuildConnectivity()
            pcbnew.ZONE_FILLER(b).Fill(b.Zones())
            pcbnew.SaveBoard(path, b)
        return path


def enche_arquivo(board, nome):
    import tempfile
    tmp = os.path.join(tempfile.gettempdir(), f"malha_{nome}_{os.getpid()}.kicad_pcb")
    pcbnew.SaveBoard(tmp, board)
    b = pcbnew.LoadBoard(tmp)
    b.BuildConnectivity()
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    return b


def gera(nome, tentativas=5):
    import random
    d = next(b for b in BOARDS if b["name"] == nome)
    melhor = None
    sementes = [int(x) for x in os.environ.get("SEMENTES", "").split(",") if x] or range(tentativas)
    for semente in sementes:
        p = Placa(d)
        p.monta()
        if semente == 0:
            sob = p.verifica_sobreposicao()
            if sob:
                print("  ATENCAO sobreposicao de componentes:", sob)
        p.contorno()
        if semente == 0:
            x0, y0, x1, y1 = p.bx
            print(f"{nome}: placa {x1 - x0:.1f} x {y1 - y0:.1f} mm")
        if os.environ.get("SO_PLACA"):
            p.salva()
            return True
        p.prepara_raster()
        ordem = None
        if semente:
            ordem = [n for n in p.netid if sum(1 for q in p.pads if q[0] == p.netid[n]) >= 2]
            random.Random(semente).shuffle(ordem)
        ok = p.roteia(ordem, tentativas=3)
        if ok:
            ok = p.faz_malha()
            print(f"    malha: ok={ok} desconectados={p.desconectados()}")
        comp = sum(pcbnew.ToMM(t.GetLength()) for t in p.trilhas)
        nota = (0 if ok else 1, p.njump, comp)
        print(f"  semente {semente}: ok={ok} jumpers={p.njump} trilhas={comp:.0f} mm")
        if melhor is None or nota < melhor[0]:
            melhor = (nota, p)
    p = melhor[1]
    path = p.salva()
    print(f"  escolhida: {melhor[0]} -> {path}")
    return melhor[0][0] == 0


if __name__ == "__main__":
    alvo = sys.argv[1:] or [b["name"] for b in BOARDS]
    for n in alvo:
        gera(n)
