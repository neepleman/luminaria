"""Gera os esquematicos KiCad 7 (.kicad_sch) a partir de design.py.

Estilo: cada pino recebe um toco de fio e um rotulo de rede (ou simbolo de
alimentacao). Pinos sem conexao recebem a marca X de no-connect.
"""
import json
import math
import os
import uuid

from design import BOARDS, POWER_NETS

AQUI = os.path.dirname(os.path.abspath(__file__))
HW = os.path.join(AQUI, "..")
SYMDIR = "/usr/share/kicad/symbols"
LIBS = {"luminaria": os.path.join(HW, "lib", "luminaria.kicad_sym")}
STUB = 2.54


# ------------------------------------------------------------ s-expr ---
def tokenize(txt):
    i, n = 0, len(txt)
    while i < n:
        c = txt[i]
        if c in "()":
            yield c
            i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while txt[j] != '"':
                if txt[j] == "\\":
                    buf.append(txt[j:j + 2])
                    j += 2
                else:
                    buf.append(txt[j])
                    j += 1
            yield ('"' + "".join(buf) + '"',)
            i = j + 1
        else:
            j = i
            while j < n and not txt[j].isspace() and txt[j] not in "()":
                j += 1
            yield txt[i:j]
            i = j


def parse(txt):
    stack = [[]]
    for t in tokenize(txt):
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0][0]


def dump(x, ind=0):
    if isinstance(x, tuple):
        return x[0]
    if isinstance(x, str):
        return x
    simples = all(not isinstance(e, list) for e in x)
    if simples:
        return "(" + " ".join(dump(e) for e in x) + ")"
    sp = "  " * (ind + 1)
    partes = [dump(x[0])]
    for e in x[1:]:
        if isinstance(e, list):
            partes.append("\n" + sp + dump(e, ind + 1))
        else:
            partes.append(" " + dump(e))
    return "(" + "".join(partes) + ")"


def unq(t):
    return t[0][1:-1] if isinstance(t, tuple) else t


_cache = {}


def lib_symbol(lib_id):
    lib, nome = lib_id.split(":")
    if lib not in _cache:
        path = LIBS.get(lib, os.path.join(SYMDIR, lib + ".kicad_sym"))
        with open(path) as f:
            _cache[lib] = parse(f.read())
    for e in _cache[lib][1:]:
        if isinstance(e, list) and e[0] == "symbol" and unq(e[1]) == nome:
            assert not any(isinstance(k, list) and k[0] == "extends" for k in e), lib_id
            return e
    raise KeyError(lib_id)


def pinos(sym):
    """{numero: (x, y, angulo)} em coordenadas da biblioteca (y para cima)."""
    out = {}
    nome = unq(sym[1])
    for sub in sym:
        if not (isinstance(sub, list) and sub[0] == "symbol"):
            continue
        _, unit, style = unq(sub[1]).rsplit("_", 2)
        if unit not in ("0", "1") or style not in ("0", "1"):
            continue
        for p in sub:
            if isinstance(p, list) and p[0] == "pin":
                at = next(k for k in p if isinstance(k, list) and k[0] == "at")
                num = next(k for k in p if isinstance(k, list) and k[0] == "number")
                out[unq(num[1])] = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0)
    assert out, nome
    return out


def embed(lib_id):
    sym = parse(dump(lib_symbol(lib_id)))  # copia
    sym[1] = ('"' + lib_id + '"',)
    return sym


# ---------------------------------------------------------- geometria ---
def r2(v):
    return round(v / 1.27) * 1.27 if abs(v / 1.27 - round(v / 1.27)) < 1e-6 else round(v, 4)


def transform(x, y, rot):
    """lib (y para cima) -> folha (y para baixo), com rotacao anti-horaria visual."""
    xs, ys = x, -y
    a = math.radians(rot)
    return (xs * math.cos(a) + ys * math.sin(a), -xs * math.sin(a) + ys * math.cos(a))


def direcao(ang):
    a = math.radians(ang)
    return (round(math.cos(a)), -round(math.sin(a)))


def U():
    return str(uuid.uuid4())


def fmt(v):
    v = round(v, 4)
    return f"{v:g}"


FX = "(effects (font (size 1.27 1.27)))"
FXH = "(effects (font (size 1.27 1.27)) hide)"


class Folha:
    def __init__(self, board):
        self.b = board
        self.root = U()
        self.items = []
        self.libs = {}
        self.npwr = 0

    def use(self, lib_id):
        if lib_id not in self.libs:
            self.libs[lib_id] = embed(lib_id)
        return lib_symbol(lib_id)

    def symbol(self, lib_id, ref, val, fp, x, y, rot, pinlist, hide_ref=False, desc="", pos=None):
        self.use(lib_id)
        (rx, ry, rj), (vx, vy, vj) = pos or ((x + 3.81, y - 5.08, ""), (x + 3.81, y + 6.35, ""))
        props = [
            ("Reference", ref, rx, ry, hide_ref, rj),
            ("Value", val, vx, vy, False, vj),
            ("Footprint", fp, x, y + 8.89, True, ""),
            ("Datasheet", "~", x, y + 8.89, True, ""),
        ]
        ef = lambda h, j: ("(effects (font (size 1.27 1.27))" + (f" (justify {j})" if j else "")
                           + (" hide" if h else "") + ")")
        p = "\n".join(
            f'    (property "{k}" "{v}" (at {fmt(px)} {fmt(py)} 0) {ef(h, j)})'
            for k, v, px, py, h, j in props)
        pins = "\n".join(f'    (pin "{n}" (uuid {U()}))' for n in pinlist)
        self.items.append(
            f'  (symbol (lib_id "{lib_id}") (at {fmt(x)} {fmt(y)} {rot}) (unit 1)\n'
            f'    (in_bom {"no" if hide_ref else "yes"}) (on_board {"no" if hide_ref else "yes"}) (dnp no)\n'
            f'    (uuid {U()})\n{p}\n{pins}\n'
            f'    (instances (project "{self.b["name"]}"\n'
            f'      (path "/{self.root}" (reference "{ref}") (unit 1))))\n  )')

    def wire(self, x1, y1, x2, y2):
        self.items.append(f'  (wire (pts (xy {fmt(x1)} {fmt(y1)}) (xy {fmt(x2)} {fmt(y2)}))'
                          f' (stroke (width 0) (type default)) (uuid {U()}))')

    def label(self, net, x, y, out_ang):
        ang = int(out_ang) % 360
        just = "left bottom" if ang in (0, 90) else "right bottom"
        self.items.append(f'  (label "{net}" (at {fmt(x)} {fmt(y)} {ang}) (fields_autoplaced)\n'
                          f'    (effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}))')

    def power(self, net, x, y, out_ang):
        lib_id = f"power:{net}"
        default = 270 if net == "GND" else 90
        rot = int(out_ang - default) % 360
        self.npwr += 1
        self.symbol(lib_id, f"#PWR{self.npwr:03d}", net, "", x, y, rot, ["1"], hide_ref=True)

    def flag(self, net, x, y):
        self.conn = False
        self.npwr += 1
        self.symbol("power:PWR_FLAG", f"#FLG{self.npwr:03d}", "PWR_FLAG", "", x, y, 0, ["1"], hide_ref=True)
        self.wire(x, y, x, y + STUB)
        self.conecta(net, x, y + STUB, 270)

    def glabel(self, net, x, y, out_ang):
        ang = int(out_ang) % 360
        just = "left" if ang == 0 else "right"
        self.items.append(f'  (global_label "{net}" (shape passive) (at {fmt(x)} {fmt(y)} {ang}) (fields_autoplaced)\n'
                          f'    (effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()})\n'
                          f'    (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {fmt(x)} {fmt(y)} 0)'
                          f' (effects (font (size 1.27 1.27)) hide)))')

    def conecta(self, net, x, y, out_ang):
        if net in POWER_NETS and getattr(self, "conn", False) and int(out_ang) % 180 == 0:
            self.glabel(net, x, y, out_ang)
        elif net in POWER_NETS:
            self.power(net, x, y, out_ang)
        else:
            self.label(net, x, y, out_ang)

    def nc(self, x, y):
        self.items.append(f'  (no_connect (at {fmt(x)} {fmt(y)}) (uuid {U()}))')

    def text(self, x, y, size, s):
        self.items.append(f'  (text "{s}" (at {fmt(x)} {fmt(y)} 0)\n'
                          f'    (effects (font (size {size} {size})) (justify left bottom)) (uuid {U()}))')

    def comp(self, c):
        sym = self.use(c["lib"])
        pp = pinos(sym)
        faltando = set(pp) - set(c["pins"])
        assert not faltando, (c["ref"], faltando)
        pts = []
        for num, (px, py, pa) in pp.items():
            dx, dy = transform(px, py, c["rot"])
            pts.append((c["x"] + dx, c["y"] + dy, (pa + c["rot"] + 180) % 360))
        lados = {round(o) for _, _, o in pts}
        x, y = c["x"], c["y"]
        if lados & {90, 270} and not lados & {0, 180} or lados == {90, 270, 180}:
            # pinos em cima/embaixo: textos a direita
            dxr = 2.54 if lados == {90, 270} else 5.08
            pos = ((x + dxr, y - 1.27, "left"), (x + dxr, y + 1.27, "left"))
        else:
            ys = [p[1] for p in pts]
            pos = ((x, min(ys) - 3.81, ""), (x, max(ys) + 3.81, ""))
        self.symbol(c["lib"], c["ref"], c["val"], c["fp"], x, y, c["rot"], sorted(pp, key=int), pos=pos)
        self.conn = len(pp) >= 3 and c["lib"].startswith("Connector")
        for num, (px, py, pa) in pp.items():
            dx, dy = transform(px, py, c["rot"])
            x, y = c["x"] + dx, c["y"] + dy
            net = c["pins"][num]
            if net is None:
                self.nc(x, y)
                continue
            out = (pa + c["rot"] + 180) % 360
            ux, uy = direcao(out)
            x2, y2 = x + ux * STUB, y + uy * STUB
            self.wire(x, y, x2, y2)
            self.conecta(net, x2, y2, out)

    def render(self):
        for c in self.b["comps"]:
            self.comp(c)
        for net, x, y in self.b["flags"]:
            self.flag(net, x, y)
        for x, y, size, s in self.b["notes"]:
            self.text(x, y, size, s)
        libs = "\n".join("    " + dump(s, 2) for s in self.libs.values())
        return (f'(kicad_sch (version 20230121) (generator eeschema)\n'
                f'  (uuid {self.root})\n  (paper "A3")\n'
                f'  (title_block (title "{self.b["title"]}") (date "2026-12-04") (rev "1")\n'
                f'    (company "Projeto Luminaria"))\n'
                f'  (lib_symbols\n{libs}\n  )\n' + "\n".join(self.items) +
                f'\n  (sheet_instances (path "/" (page "1")))\n)\n')


def projeto(nome, d):
    with open(os.path.join(d, nome + ".kicad_pro"), "w") as f:
        json.dump({"meta": {"filename": nome + ".kicad_pro", "version": 1}}, f, indent=2)
    with open(os.path.join(d, "sym-lib-table"), "w") as f:
        f.write('(sym_lib_table\n  (lib (name "luminaria")(type "KiCad")(uri "${KIPRJMOD}/../lib/luminaria.kicad_sym")(options "")(descr ""))\n)\n')
    with open(os.path.join(d, "fp-lib-table"), "w") as f:
        f.write('(fp_lib_table\n  (lib (name "luminaria")(type "KiCad")(uri "${KIPRJMOD}/../lib/luminaria.pretty")(options "")(descr ""))\n)\n')


if __name__ == "__main__":
    for b in BOARDS:
        d = os.path.join(HW, b["name"])
        os.makedirs(d, exist_ok=True)
        projeto(b["name"], d)
        with open(os.path.join(d, b["name"] + ".kicad_sch"), "w") as f:
            f.write(Folha(b).render())
        print("ok", b["name"])
