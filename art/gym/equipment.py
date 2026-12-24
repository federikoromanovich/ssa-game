"""Sports fixtures in metres, with Y up. Geometry is static for the gym light bake."""

from math import cos, sin, sqrt, tau


def build(g):
    g.material("Porcelain", "#fbf6e8", rough=0.41, texture="paint")
    g.material("Oxblood", "#a02825", rough=0.44, texture="paint")
    g.material("Rim", "#ee4c23", rough=0.28, metal=0.2)
    g.material("Rig", "#414e63", rough=0.38, metal=0.36)
    g.material("Zinc", "#bbc6cc", rough=0.32, metal=0.65)
    g.material("Cord", "#fff4d8", rough=0.85)
    g.material("Varnish", "#ffedca", rough=0.36, texture="wood")
    g.material("Indigo", "#24477d", rough=0.42, texture="paint")
    g.material("Tread", "#22273a", rough=0.84, texture="rubber")
    g.material("Hide", "#ec6929", rough=0.59, texture="rubber")
    g.material("HideWorn", "#d65727", rough=0.68, texture="rubber")
    g.material("Piping", "#2f2023", rough=0.78)
    _hoop(g, 1)
    _hoop(g, -1)
    _wall_bars(g)
    _cart(g)
    g.group("LooseBall")
    _basketball(g, (3.35, 0.121, -2.83), -0.83, -0.14, 0.57, "Hide", 48)


def _hoop(g, facing):
    """Local depth starts at the end wall and increases towards midcourt."""
    g.group("HoopNorth" if facing == 1 else "HoopSouth")

    def p(x, y, depth):
        return x, y, facing * (depth - 5)

    # Cantilever and diagonal ties extend past the board's silhouette.
    for x in (-0.54, 0.54):
        g.box("Rig", p(x, 3.65, 0.024), (0.115, 1.18, 0.048), bevel=0.007)
        for y in (3.11, 3.65, 4.19):
            g.rod("Zinc", p(x, y, 0.048), p(x, y, 0.065), 0.019, 6)
        for y in (3.20, 3.78):
            g.box("Rig", p(x, y, 0.237), (0.052, 0.051, 0.40), bevel=0.005)
        g.rod("Rig", p(x, 4.11, 0.032), p(x, 3.78, 0.425), 0.023)
        g.rod("Rig", p(x, 3.78, 0.035), p(x, 3.20, 0.425), 0.016)
        g.rod("Rig", p(x, 4.11, 0.032), p(-x, 3.78, 0.407), 0.014)
        g.box("Rig", p(x, 3.49, 0.433), (0.086, 0.71, 0.024), bevel=0.004)

    g.box("Porcelain", p(0, 3.355, 0.466), (1.55, 1.03, 0.048), bevel=0.012)
    # Four separate strokes avoid overlapping faces at the corners.
    for width, height, bottom, stroke in ((1.48, 0.955, 2.88, 0.035), (0.59, 0.45, 3.05, 0.04)):
        for sign in (-1, 1):
            g.box("Oxblood", p(sign * (width - stroke) / 2, bottom + height / 2, 0.491),
                  (stroke, height - 2 * stroke, 0.002))
            y = bottom + height / 2 + sign * (height - stroke) / 2
            g.box("Oxblood", p(0, y, 0.491), (width, stroke, 0.002))
    for x in (-0.54, 0.54):
        for y in (3.20, 3.78):
            g.rod("Zinc", p(x, y, 0.49), p(x, y, 0.498), 0.012, 6)
    g.box("Oxblood", p(0, 2.857, 0.467), (1.57, 0.085, 0.088), bevel=0.016)

    g.box("Rim", p(0, 3.014, 0.502), (0.20, 0.15, 0.022), bevel=0.005)
    g.box("Rim", p(0, 3.033, 0.566), (0.146, 0.021, 0.132), bevel=0.005)
    for sign in (-1, 1):
        for y in (2.96, 3.067):
            g.rod("Zinc", p(0.078 * sign, y, 0.506), p(0.078 * sign, y, 0.522), 0.011, 6)
        g.rod("Rim", p(0.067 * sign, 2.966, 0.512), p(0.19 * sign, 3.039, 0.71), 0.009)

    # The upper lip is at 3.05 m. Inner diameter is 45 cm.
    def radial(angle, r, h):
        return p(r * cos(angle), h, 0.85 + r * sin(angle))

    g.tube("Rim", [radial(i * tau / 64, 0.236, 3.039) for i in range(64)],
           0.011, 10, closed=True)

    # Each eye supports two opposing strands. They share the knots in successive rows.
    profile = (0.236, 0.209, 0.181, 0.158, 0.143, 0.134, 0.129, 0.129, 0.135)
    for eye in range(12):
        a = (eye + 0.5) * tau / 12
        hook = [radial(a + t * 0.061, 0.236, 3.033 - 0.023 * (1 - t * t))
                for t in (-1, -0.5, 0, 0.5, 1)]
        g.tube("Rim", hook, 0.0038, 5)
        for sign in (-1, 1):
            strand = []
            for i, radius in enumerate(profile):
                angle = a + sign * i * tau / 24
                y = 3.011 - 0.05 * i + 0.004 * sin(angle * 3) * i / 8
                knot = radial(angle, radius, y)
                strand.append(knot)
                if sign > 0:
                    g.ball("Cord", knot, 0.005, sides=6, rings=4)
            g.tube("Cord", strand, 0.0031, 5)
    hem = [radial(i * tau / 24, 0.135, 2.611 + 0.004 * sin(i * tau / 8)) for i in range(24)]
    g.tube("Cord", hem, 0.0038, 6, closed=True)


def _wall_bars(g):
    g.group("WallBars")
    for x in (-0.784, 0, 0.784):
        g.box("Indigo", (x, 1.24, -4.827), (0.070, 2.40, 0.11), bevel=0.009)
        g.box("Tread", (x, 0.031, -4.827), (0.082, 0.062, 0.123), bevel=0.008)
        # The pull-up rung projects further from the wall.
        g.box("Indigo", (x, 2.391, -4.789), (0.08, 0.118, 0.178), bevel=0.012)
        for y in (0.27, 1.185, 2.10):
            g.box("Rig", (x, y, -4.991), (0.081, 0.162, 0.018), bevel=0.004)
            g.box("Rig", (x, y, -4.929), (0.047, 0.049, 0.112), bevel=0.004)
            g.rod("Zinc", (x, y, -4.776), (x, y, -4.765), 0.013, 8)
    for i in range(13):
        y, z = (2.391, -4.741) if i == 12 else (0.18 + i * 0.183, -4.811)
        g.rod("Varnish", (-0.815, y, z), (0.815, y, z), 0.0195, 16)
        for side in (-1, 1):
            # Dark sockets around the ends of the lacquered beech.
            for a, b in ((0.033, 0.043), (0.742, 0.753)):
                g.rod("Rig", (side * a, y, z), (side * b, y, z), 0.024, 12)


def _basketball(g, center, yaw, pitch, roll, leather, sides):
    """Four channels fitted to a size-7 ball. Rotate the panel pattern on each one."""
    g.ball(leather, center, 0.12, sides=sides, rings=sides // 2)
    cy, sy, cp, sp, cr, sr = cos(yaw), sin(yaw), cos(pitch), sin(pitch), cos(roll), sin(roll)

    def point(x, y, z, r=0.119):
        x, y = cr * x - sr * y, sr * x + cr * y
        y, z = cp * y - sp * z, sp * y + cp * z
        x, z = cy * x + sy * z, -sy * x + cy * z
        return center[0] + r * x, center[1] + r * y, center[2] + r * z

    arcs = [[], [], [], []]
    samples = sides + 8
    for i in range(samples):
        t = i * tau / samples
        c, s = cos(t), sin(t)
        arcs[0].append(point(0, c, s))
        arcs[1].append(point(c, 0, s))
        # Two curved side panels, narrow at the equator and wider near the poles.
        x = 0.555 - 0.165 * cos(2 * t)
        r = sqrt(1 - x * x)
        arcs[2].append(point(x, r * s, r * c))
        arcs[3].append(point(-x, r * s, r * c))
    for arc in arcs:
        g.tube("Piping", arc, 0.0033, 6, closed=True)
    if sides >= 28:
        valve = (0.2, 0.33, sqrt(1 - 0.2**2 - 0.33**2))
        g.rod("Piping", point(*valve, 0.116), point(*valve, 0.1204), 0.005, 12)


def _caster(g, x, z):
    g.rod("Tread", (x - 0.018, 0.048, z), (x + 0.018, 0.048, z), 0.048, 20)
    g.rod("Zinc", (x - 0.02, 0.048, z), (x + 0.02, 0.048, z), 0.028, 16)
    g.rod("Rig", (x - 0.035, 0.048, z), (x + 0.035, 0.048, z), 0.009, 8)
    for side in (-1, 1):
        g.box("Zinc", (x + side * 0.026, 0.074, z), (0.01, 0.08, 0.028), bevel=0.003)
    g.box("Zinc", (x, 0.11, z), (0.065, 0.014, 0.05), bevel=0.004)
    g.rod("Rig", (x, 0.117, z), (x, 0.154, z), 0.016)


def _cart(g):
    g.group("BallCart")
    left, right = 3.105, 3.735
    back, front = -4.32, -3.28
    for x in (left, right):
        for z in (back, front):
            _caster(g, x, z)
            g.rod("Indigo", (x, 0.14, z), (x, 0.754, z), 0.021, 12)
            for y in (0.17, 0.58):
                g.rod("Zinc", (x, y - 0.026, z), (x, y + 0.026, z), 0.023, 12)
            g.ball("Indigo", (x, 0.754, z), 0.021, sides=10, rings=6)

    # Bent tubular handle with a rubber grip and two enamel bands.
    g.tube("Indigo", [(left, 0.74, back), (left, 0.902, -4.378),
                      (3.127, 0.946, -4.39), (3.16, 0.958, -4.39),
                      (3.68, 0.958, -4.39), (3.713, 0.946, -4.39),
                      (right, 0.902, -4.378), (right, 0.74, back)], 0.018, 12)
    g.rod("Tread", (3.19, 0.958, -4.39), (3.65, 0.958, -4.39), 0.027, 16)
    for x in (3.19, 3.65):
        g.rod("Rim", (x - 0.009, 0.958, -4.39), (x + 0.009, 0.958, -4.39), 0.028, 16)

    for level, y in enumerate((0.17, 0.58)):
        # Side rails form a shallow basket on each tier. Leave room to lift balls out.
        for x in (left, right):
            for h in (y, y + 0.119):
                g.rod("Porcelain", (x, h, back), (x, h, front), 0.011)
            for i in range(1, 10):
                z = back + i * (front - back) / 10
                g.rod("Zinc", (x, y, z), (x, y + 0.119, z), 0.0038, 6)
        for z in (back, front):
            for h in (y, y + 0.119):
                g.rod("Porcelain", (left, h, z), (right, h, z), 0.014)
            for i in range(1, 6):
                x = left + i * (right - left) / 6
                g.rod("Zinc", (x, y, z), (x, y + 0.119, z), 0.0038, 6)

        # Each pair of rails cradles a row of four balls.
        ball_y = y + sqrt((0.12 + 0.011) ** 2 - 0.075**2)
        for row, x in enumerate((3.275, 3.565)):
            for rx in (x - 0.075, x + 0.075):
                g.rod("Zinc", (rx, y, back), (rx, y, front), 0.011)
            for j in range(4):
                if level and row == 0 and j == 3:
                    continue  # The missing ball is on the floor beside the cart.
                index = 8 * level + 4 * row + j
                yaw = -1.38 + 0.82 * cos(index * 2.2)
                pitch = -0.35 + 0.63 * sin(index * 1.91)
                leather = "HideWorn" if index % 3 == 2 else "Hide"
                _basketball(g, (x, ball_y, -4.16 + 0.24 * j), yaw, pitch, index * 0.76,
                            leather, 28 if level else 24)
