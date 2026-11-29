"""Teaching diagrams as inline SVG. Colours come from CSS classes (see the .dg rules in telim.css), so the same drawing works
on the navy and the white pages. Nothing here uses numbers from a standard: the drawings show an idea, not a measurement."""


def _marker(uid, cls=""):
    return (f'<marker id="{uid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path class="ah {cls}" d="M0 0 L10 5 L0 10 z"/></marker>')


def _svg(w, h, body, label):
    return (f'<svg class="dg" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}" '
            f'preserveAspectRatio="xMidYMid meet">{body}</svg>')


def _box(x, y, w, h, text, cls="bx"):
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="9"/><text x="{x + w / 2}" y="{y + h / 2 + 5}">{text}</text>'


def loops(closed):
    """Open loop: command -> controller -> actuator -> result. Closed loop adds a sensor that feeds the result back."""
    uid = "cl" if closed else "op"
    a, g = f"a-{uid}", f"g-{uid}"
    defs = f"<defs>{_marker(a)}{_marker(g, 'g')}</defs>"
    if not closed:
        y, h = 28, 44
        boxes = [("Əmr", 6, 88), ("Nəzarətçi", 144, 116), ("Aktuator", 310, 104), ("Nəticə", 458, 76)]
        body = defs + "".join(_box(x, y, w, h, t) for t, x, w in boxes)
        for (t1, x1, w1), (t2, x2, w2) in zip(boxes, boxes[1:]):
            body += f'<line class="ar" x1="{x1 + w1 + 3}" y1="{y + h / 2}" x2="{x2 - 4}" y2="{y + h / 2}" marker-end="url(#{a})"/>'
        return _svg(540, 100, body, "Açıq dövrə: əmr, nəzarətçi, aktuator, nəticə. Geribildirim yoxdur.")
    y, h = 20, 44
    cx = 128
    top = [("Əmr", 6, 80), ("Nəzarətçi", 156, 108), ("Aktuator", 292, 100), ("Nəticə", 424, 92)]
    body = defs + "".join(_box(x, y, w, h, t) for t, x, w in top)
    body += f'<circle class="jn" cx="{cx}" cy="{y + h / 2}" r="12"/><path class="sgp" d="M{cx - 22} {y + 6.5} h9 M{cx - 17.5} {y + 2} v9 M{cx + 7} {y + 44.5} h9"/>'
    mid = y + h / 2
    body += f'<line class="ar" x1="89" y1="{mid}" x2="{cx - 15}" y2="{mid}" marker-end="url(#{a})"/>'
    body += f'<line class="ar" x1="{cx + 13}" y1="{mid}" x2="152" y2="{mid}" marker-end="url(#{a})"/>'
    body += f'<line class="ar" x1="267" y1="{mid}" x2="288" y2="{mid}" marker-end="url(#{a})"/>'
    body += f'<line class="ar" x1="395" y1="{mid}" x2="420" y2="{mid}" marker-end="url(#{a})"/>'
    body += _box(262, 98, 112, 40, "Sensor", "bx sn")
    body += f'<path class="ar fb" d="M470 {y + h + 2} V118 H378" marker-end="url(#{g})"/>'
    body += f'<path class="ar fb" d="M258 118 H{cx} V{y + h + 15}" marker-end="url(#{g})"/>'
    body += f'<text class="cap" x="193" y="110">geribildirim</text>'
    return _svg(540, 150, body, "Qapalı dövrə: sensor nəticəni ölçür və nəzarətçiyə qaytarır.")


def _stair(x0, base, w0, height, step, slope):
    n = round(height / step)
    out = "".join(f'<rect class="lay" x="{x0}" y="{base - (i + 1) * step:.1f}" width="{w0 - (i + 0.5) * step * slope:.1f}" height="{step:.1f}"/>' for i in range(n))
    out += f'<line class="ideal" x1="{x0 + w0}" y1="{base}" x2="{x0 + w0 - height * slope:.1f}" y2="{base - height}"/>'
    out += f'<line class="gnd" x1="{x0 - 6}" y1="{base}" x2="{x0 + w0 + 8}" y2="{base}"/>'
    return out


def layers():
    """The same sloped wall printed with thick layers and with thin layers. The dashed line is the surface the model asks for."""
    body = _stair(14, 206, 210, 180, 30, 0.85) + _stair(286, 206, 210, 180, 10, 0.85)
    return _svg(520, 226, body, "Eyni maili divar: solda qalın laylarla pilləli, sağda nazik laylarla hamar.")


def infill():
    """Inside of a printed part, seen from above: few inner lines against many. The inner lines run into the wall."""
    def square(x, size, count):
        top, e = 8, 5                       # e is half the wall's stroke width, so the lines meet the wall
        step = (size - 2 * e) / (count + 1)
        s = f'<rect class="wall" x="{x}" y="{top}" width="{size}" height="{size}" rx="3"/>'
        for i in range(1, count + 1):
            o = e + i * step
            s += f'<line class="inf" x1="{x + o:.1f}" y1="{top + e}" x2="{x + o:.1f}" y2="{top + size - e}"/>'
            s += f'<line class="inf" x1="{x + e}" y1="{top + o:.1f}" x2="{x + size - e}" y2="{top + o:.1f}"/>'
        return s
    return _svg(520, 226, square(14, 210, 3) + square(286, 210, 12), "Detalın içi: solda az doldurma, sağda çox doldurma.")


def kerf_section():
    """Side view: the beam focuses to a point at the top of the sheet and removes a thin strip. The strip is the kerf."""
    a = "a-kerf"
    body = f"<defs>{_marker(a)}</defs>"
    body += '<rect class="plate" x="14" y="92" width="224" height="36"/><rect class="plate" x="262" y="92" width="224" height="36"/>'
    body += '<text class="cap" x="126" y="116">material</text><text class="cap" x="374" y="116">material</text>'
    body += '<rect class="bx" x="208" y="4" width="84" height="30" rx="7"/><text x="250" y="25">lazer</text>'
    body += '<polygon class="beam" points="226,34 274,34 253,92 247,92"/><polygon class="beam" points="247,92 253,92 256,128 244,128"/>'
    body += '<circle class="spot" cx="250" cy="92" r="5"/>'
    body += '<line class="ext" x1="238" y1="128" x2="238" y2="164"/><line class="ext" x1="262" y1="128" x2="262" y2="164"/>'
    body += f'<line class="ar" x1="212" y1="152" x2="236" y2="152" marker-end="url(#{a})"/><line class="ar" x1="288" y1="152" x2="264" y2="152" marker-end="url(#{a})"/>'
    body += '<text class="lab" x="250" y="184">kerf</text>'
    return _svg(500, 190, body, "Lazer kəsmənin kəsiyi: şüa nazik bir zolaq götürür, bu zolaq kerf adlanır.")


def kerf_effect():
    """Top view of the drawn contours with the kerf strip centred on each line. It deliberately does not show the finished part:
    the learner works out which side of the line loses material."""
    body = '<rect class="plate" x="4" y="4" width="492" height="150" rx="6"/>'
    body += '<rect class="strip" x="30" y="36" width="190" height="84"/><rect class="nom" x="30" y="36" width="190" height="84"/>'
    body += '<circle class="strip" cx="370" cy="78" r="42"/><circle class="nom" cx="370" cy="78" r="42"/>'
    body += '<text class="cap" x="125" y="83">hissə</text><text class="cap" x="370" y="83">deşik</text>'
    body += '<text class="lab" x="125" y="180">xarici kontur</text><text class="lab" x="370" y="180">deşiyin konturu</text>'
    return _svg(500, 190, body, "Üstdən görünüş: çəkilən kontur xətti və xəttin ortasından keçən kerf zolağı.")
