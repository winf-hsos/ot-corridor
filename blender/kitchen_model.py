"""The tea kitchen OT 0012, modelled by hand after the video."""
from helpers import *

group("props", "kitchen")

# ------------------------------------------------------------------ room shell
X0, X1, Y0, Y1, H = -4.98, -1.57, 5.60, 7.95, 2.71
group("floor")
box("tiles", X0, -1.36, Y0, Y1, -.05, 0, 0)
group("shell")
box("ceiling", X0, X1, Y0, Y1, H, H + .05, 0)
box("wall", X0 - .05, X0, Y0, Y1, 0, H, 0)
box("wall", X0, X1, Y0 - .05, Y0, 0, H, 0)
box("wall", X0, X1, Y1, Y1 + .05, 0, H, 0)
box("wall", -1.86, X1, 7.12, Y1, 0, H, 0)
for a in ((X0, X0 + .011, Y0, 7.35), (X0, X1, Y0, Y0 + .011), (X1 - .012, X1, Y0, 5.89), (-1.871, -1.35, 7.109, 7.121), (-1.871, -1.859, 7.12, 7.37)):
    box("skirting", *a, 0, .06, .001)
lamp(-2.6, 6.75, 16); lamp(-3.95, 6.75, 16)
lathe("lacquer", [(0, -.045), (.035, -.045), (.05, -.03), (.052, 0)], -3.3, 6.75, H)

# ------------------------------------------------------------------ fitted units
FRONT = 7.35   # y of the unit fronts


def unit(mat, u0, u1, h0, h1, w0, w1, bevel=.0015):
    """u along the units from the back wall, h height, w towards the room (0 at the fronts)."""
    return box(mat, X0 + u0, X0 + u1, FRONT - w1, FRONT - w0, h0, h1, bevel)


def U(u, h, w):
    return (X0 + u, FRONT - w, h)


def handle(u0, u1, h, w=0.):   # flat bar handle on two posts
    unit("steel", u0, u1, h - .005, h + .005, w + .026, w + .034, .001)
    for u in (u0, u1 - .009):
        unit("steel", u, u + .009, h - .005, h + .005, w, w + .027, .001)


group("units")
TOP, LEN, DEEP = .92, 3.12, -.595
unit("lacquer", .002, .503, .1, 2.02, DEEP, -.022, .001)
unit("lacquer", .004, .501, .104, 1.252, -.020, 0); unit("lacquer", .004, .501, 1.256, 2.018, -.020, 0)
handle(.30, .45, 1.205); handle(.30, .45, 1.305)
unit("plinth", 0, LEN, 0, .1, DEEP, -.06, 0)
SU0, SU1, BU0, BU1, BW0, BW1 = 1.80, 2.43, 2.045, 2.385, -.49, -.12   # sink: outline and bowl
unit("gap", .51, BU0 - .01, .1, TOP - .042, DEEP, -.024, 0); unit("gap", BU1 + .01, LEN - .002, .1, TOP - .042, DEEP, -.024, 0); unit("gap", BU0 - .01, BU1 + .01, .1, TOP - .042, -.06, -.024, 0)
for a in ((.505, BU0 - .004, DEEP, .02), (BU1 + .004, LEN - .001, DEEP, .02), (BU0 - .004, BU1 + .004, DEEP, BW0 - .004), (BU0 - .004, BU1 + .004, BW1 + .004, .02)):
    unit("worktop", a[0], a[1], TOP - .04, TOP, a[2], a[3], 0)
unit("splashback", .505, LEN - .001, TOP, 1.43, DEEP - .004, DEEP + .004, 0)
unit("gap", 1.96, 1.962, TOP, 1.43, DEEP + .004, DEEP + .0045, 0)
G = .0015
for a, b, kind in ((.51, .91, "deep"), (.91, 1.46, "drawer"), (1.46, 1.91, "dishwasher"), (1.91, 2.16, "door"), (2.16, 2.46, "door"), (2.46, 3.06, "drawer"), (3.06, LEN, "filler")):
    a, b, m = a + G, b - G, (a + b) / 2
    if kind == "dishwasher":
        unit("silver", a, b, .765, .875, -.02, .002); unit("gloss", a + .02, b - .02, .795, .85, .002, .0035, .0005)
        unit("blackPlastic", m - .08, m + .08, .772, .79, .001, .006, .002)
        for k in range(5):
            unit("greyPlastic", b - .06 - k * .022, b - .05 - k * .022, .82, .826, .0035, .0045, 0)
        unit("lacquer", a, b, .104, .762, -.02, 0)
    elif kind == "drawer":
        unit("lacquer", a, b, .104, .722, -.02, 0); unit("lacquer", a, b, .7255, .875, -.02, 0)
        handle(m - .08, m + .08, .80); handle(m - .08, m + .08, .665)
    elif kind == "deep":
        unit("lacquer", a, b, .104, .485, -.02, 0); unit("lacquer", a, b, .4885, .875, -.02, 0)
        handle(m - .08, m + .08, .815); handle(m - .08, m + .08, .43)
    else:
        unit("lacquer", a, b, .104, .875, -.02, 0)
        if kind == "door":
            handle(a + .05, b - .05, .83)
# wall cupboards
unit("gap", .51, LEN - .002, 1.432, 2.018, DEEP, -.294, 0)
unit("lacquer", .508, LEN - .001, 1.43, 1.436, DEEP, -.292, 0); unit("lacquer", .508, LEN - .001, 2.012, 2.02, DEEP, -.292, 0)
for a, b, right in ((.51, 1.01, 1), (1.01, 1.51, 1), (1.51, 2.06, 1), (2.06, 2.61, 0), (2.61, LEN, 0)):
    unit("lacquer", a + G, b - G, 1.432, 2.018, -.290, -.270)
    handle(*((b - .20, b - .05) if right else (a + .05, a + .20)), 1.475, -.270)
unit("brushed", .515, 1.005, 1.375, 1.43, DEEP + .01, -.262, .002); unit("gloss", .55, .97, 1.3735, 1.3755, DEEP + .06, -.30, 0)
for image, u, h, w, hh in (("note-keys", .70, 1.62, .21, .137), ("first-aid", 2.74, 1.86, .10, .15), ("note-quote", 2.90, 1.60, .148, .105)):
    with placed(*U(u, h, -.270)):
        decal(image, w, hh)

# ------------------------------------------------------------------ things on the worktop
group("props")
# hob with two cast plates and rotary knobs
unit("brushed", .60, .885, TOP, TOP + .006, -.52, -.03, .003)
for w, r in ((-.40, .075), (-.205, .092)):
    lathe("chrome", [(r + .009, .005), (r + .009, .010), (r + .003, .012)], *U(.755, TOP, w)); lathe("hotplate", [(r + .003, .010), (r, .016), (r * .35, .016), (r * .3, .0145), (0, .0145)], *U(.755, TOP, w))
for u in (.67, .705):
    lathe("steel", [(.013, .006), (.013, .022), (.011, .025), (0, .025)], *U(u, TOP, -.075), sides=24)
# kitchen rolls, bottles
for u, w in ((.555, -.12), (.565, -.225)):
    lathe("paper", [(.02, .003), (.036, .003), (.037, .01), (.037, .235), (.036, .24), (.02, .24)], *U(u, TOP, w)); lathe("cloth", [(.02, .24), (.019, .18), (0, .18)], *U(u, TOP, w))
BOTTLE = [(0, .002), (.03, .002), (.034, .012), (.034, .13), (.028, .165), (.013, .20), (.012, .235), (.014, .238), (.014, .245), (.010, .245)]
for u, w in ((.555, -.36), (.56, -.45), (.56, -.53), (.625, -.555)):
    lathe("clear", BOTTLE, *U(u, TOP, w), sides=28)
lathe("blue", [(0, .002), (.032, .002), (.034, .01), (.034, .15), (.026, .18), (.012, .2)], *U(.70, TOP, -.56)); lathe("blue", [(.014, .198), (.014, .22), (0, .22)], *U(.70, TOP, -.56), sides=20)


def microwave(u, wide, body, bar):
    h = .275
    unit(body, u, u + wide, TOP + .012, TOP + h, -.50, -.135, .006)
    for a in (.03, wide - .05):
        for b in (-.47, -.18):
            unit("blackPlastic", u + a, u + a + .02, TOP, TOP + .013, b, b + .02, 0)
    split = u + wide * .76
    unit("silver", u + .003, u + wide - .003, TOP + .015, TOP + h - .003, -.135, -.118, .004)
    unit("darkGlass", u + .018, split - .016, TOP + .035, TOP + h - .022, -.118, -.1165, .0005)
    unit("blackPlastic", split + .004, u + wide - .01, TOP + .022, TOP + h - .01, -.118, -.1165, .0005)
    tube(bar, [U(split - .008, TOP + .045, -.118), U(split - .008, TOP + .06, -.092), U(split - .008, TOP + .14, -.086), U(split - .008, TOP + .22, -.092), U(split - .008, TOP + .235, -.118)], .008, flat=.7)
    m = (split + u + wide) / 2
    unit("display", m - .025, m + .022, TOP + h - .045, TOP + h - .03, -.1166, -.116, 0)
    for k, hh in enumerate((.145, .075)):
        rod("silver", U(m, TOP + hh, -.1165), U(m, TOP + hh, -.098), .019, .0175, 32)
    for k in range(4):
        unit("silver", m - .028, m - .016, TOP + .19 + k * .009, TOP + .194 + k * .009, -.1166, -.116, 0); unit("silver", m + .012, m + .024, TOP + .19 + k * .009, TOP + .194 + k * .009, -.1166, -.116, 0)


microwave(.895, .42, "silver", "steel"); microwave(1.33, .435, "silver", "steel")
lathe("bowl", [(0, .004), (.075, .004), (.105, .03), (.13, .085), (.142, .088), (.142, .091), (.127, .090), (.10, .034), (.07, .009), (0, .009)], *U(1.05, TOP + .275, -.33), sides=56)
for k in range(3):   # stacked black sieves
    with placed(*U(1.235, TOP + .277 + k * .026, -.30 - k * .006), 0, .08 * k):
        lathe("blackPlastic", [(0, 0), (.028, 0), (.047, .035), (.051, .036), (.051, .038), (.045, .037), (.027, .004), (0, .004)])
with placed(*U(1.57, TOP + .275, -.34), -.6):   # vacuum jug
    lathe("steel", [(0, 0), (.058, 0), (.061, .004), (.062, .02), (.061, .13), (.055, .165), (.042, .195), (.038, .205)], rounded=0); lathe("blackPlastic", [(.0385, .203), (.041, .206), (.041, .225), (.034, .243), (.012, .25), (0, .25)])
    tube("blackPlastic", [(.036, 0, .228), (.075, 0, .236), (.1, 0, .20), (.098, 0, .13), (.078, 0, .075), (.06, 0, .055)], .0095, flat=.65); tube("blackPlastic", [(-.03, 0, .225), (-.052, 0, .238)], .012, steps=2)
    rod("red", (0, -.061, .085), (0, -.0625, .085), .016)
# sink with drainer
for a in ((SU0, BU0, -.53, -.055), (BU1, SU1, -.53, -.055), (BU0, BU1, -.53, BW0), (BU0, BU1, BW1, -.055)):
    unit("brushed", a[0], a[1], TOP, TOP + .004, a[2], a[3], 0)
for a in ((BU0 - .002, BU0, BW0, BW1), (BU1, BU1 + .002, BW0, BW1), (BU0, BU1, BW0 - .002, BW0), (BU0, BU1, BW1, BW1 + .002)):
    unit("brushed", a[0], a[1], TOP - .155, TOP + .0045, a[2], a[3], 0)
unit("brushed", BU0, BU1, TOP - .157, TOP - .155, BW0, BW1, 0)
lathe("chrome", [(.034, 0), (.032, .002), (.02, .0005), (0, .0005)], *U(2.215, TOP - .155, -.30)); lathe("gloss", [(.017, .0008), (0, .0008)], *U(2.215, TOP - .155, -.30))
for k in range(9):
    tube("brushed", [U(SU0 + .025, TOP + .004, -.46 + k * .042), U(BU0 - .02, TOP + .004, -.46 + k * .042)], .0045, steps=0, flat=.6)
with placed(*U(2.02, TOP + .004, -.505), 0):   # mixer tap
    lathe("chrome", [(.026, 0), (.026, .006), (.021, .01), (.021, .075), (.018, .09), (0, .093)])
    tube("chrome", [(0, -.01, .06), (.05, -.05, .10), (.11, -.10, .135), (.135, -.12, .135), (.137, -.122, .118)], .010); tube("chrome", [(0, 0, .092), (-.01, .01, .115), (-.035, .02, .15)], .006, flat=.6)
with placed(*U(1.90, TOP + .004, -.49)):   # hand soap
    lathe("gloss", [(0, 0), (.029, 0), (.031, .004), (.031, .115), (.026, .13), (.012, .137), (.012, .152), (0, .152)]); rod("gloss", (0, 0, .15), (0, 0, .172), .004); tube("gloss", [(.008, 0, .173), (-.034, -.01, .172)], .0055, steps=0)
    box("paper", -.021, .021, -.0322, -.029, .03, .09, .001)
with placed(*U(1.985, TOP + .004, -.535)):   # washing-up liquid
    lathe("soapGreen", [(0, 0), (.028, 0), (.031, .006), (.027, .06), (.031, .11), (.024, .145), (.012, .158), (0, .158)], rounded=3); lathe("red", [(.013, .156), (.013, .172), (.006, .18), (.005, .195), (0, .195)])


def mug(mat, x, y, z, turn=0, h=.09, r=.039):
    with placed(x, y, z, turn):
        lathe(mat, [(0, 0), (r * .8, 0), (r * .92, .004), (r, .02), (r, h - .001), (r - .0015, h), (r - .003, h - .001), (r - .003, .012), (0, .006)])
        tube(mat, [(r - .002, 0, h * .82), (r + .018, 0, h * .84), (r + .027, 0, h * .55), (r + .016, 0, h * .25), (r - .002, 0, h * .2)], .0048)


for u, w, t in ((1.80, -.50, 2.4), (1.93, -.33, 2.0)):
    mug("china", *U(u, TOP + .009, w), t)
    with placed(*U(u, TOP + .009, w)):
        lathe("blue", [(.0394, .018), (.0396, .02), (.0396, .058), (.0394, .06)])
lathe("clear", [(0, .002), (.027, .002), (.029, .006), (.034, .115), (.032, .115), (.027, .009), (0, .007)], *U(2.005, TOP + .009, -.25), sides=32)


def crumple(i, j):   # dish cloth: a flat heap with sharp folds
    a, b = (i - .5) * 2, (j - .5) * 2
    k = Vector((a * 1.7, b * 1.7, .3))
    fold = abs(noise.noise(k * 1.3)) * .9 + abs(noise.noise(k * 2.9 + Vector((4, 1, 2)))) * .45
    edge = max(abs(a), abs(b))
    pull = 1 + .22 * noise.noise(Vector((a * 2, b * 2, 9)))
    return Vector((*U(1.80, TOP + .003, -.115)[:2], TOP)) + Vector((a * .125 * pull, b * .085 * pull + .02 * a, .006 + (1 - edge ** 3) * .035 + fold * .055 * (1 - .55 * edge)))


sheet_grid("cloth", 90, 90, crumple)
# filter coffee machine
with placed(*U(2.545, TOP, -.33), .15):
    box("silver", -.085, .085, -.125, .10, 0, .022, .01, 4); box("silver", -.08, .0, .0, .10, .02, .30, .008, 4); box("clear", -.082, .0, -.005, .102, .16, .345, .006, 4); box("gloss", -.066, -.018, -.0025, .001, .09, .125, .001)
    for k in (.05, .07):
        rod("chrome", (-.042, 0, k), (-.042, -.008, k), .008)
    with placed(.03, -.045, 0):
        lathe("hotplate", [(.068, .022), (.068, .026), (0, .026)])
        lathe("clear", [(0, .028), (.058, .028), (.066, .05), (.064, .09), (.05, .125), (.045, .14)]); lathe("coffee", [(0, .030), (.056, .030), (.0635, .05), (.0635, .058), (0, .058)])
        lathe("steel", [(.046, .138), (.047, .15), (.045, .152)]); lathe("blackPlastic", [(.05, .15), (.053, .156), (.053, .172), (.03, .175)])
        lathe("steel", [(.053, .172), (.058, .19), (.077, .275), (.079, .29), (.077, .291)]); lathe("blackPlastic", [(.079, .291), (.081, .294), (.079, .297)]); lathe("steel", [(.081, .296), (.083, .30), (.082, .317), (.074, .326), (0, .33)])
        tube("blackPlastic", [(.0, -.076, .295), (.0, -.115, .29), (.0, -.12, .24), (.0, -.108, .19)], .011, flat=1.3); tube("blackPlastic", [(0, -.05, .145), (0, -.098, .14), (0, -.105, .09), (0, -.088, .045)], .010, flat=1.3)
# milk frother
with placed(*U(2.725, TOP, -.38), .4):
    lathe("silver", [(0, .01), (.055, .01), (.055, .15), (.05, .19)]); lathe("blackPlastic", [(0, 0), (.058, 0), (.058, .012), (.054, .014)]); lathe("blackPlastic", [(.051, .188), (.053, .20), (.046, .212), (0, .215)])
    box("blackPlastic", -.014, .014, -.085, -.045, .03, .20, .008, 4)
# fully automatic espresso machine with mirrored front
with placed(*U(2.955, TOP, -.31), 0):
    box("silver", -.115, .115, -.13, .19, .015, .30, .008, 4); box("mirror", -.112, .112, -.137, -.128, .075, .295, .003); box("gloss", -.035, .06, -.150, -.134, .16, .292, .003)
    box("displayRed", -.012, .032, -.1512, -.150, .262, .268, 0); lathe_ring = [(.024, 0), (.026, .003), (.022, .004)]
    with placed(.012, -.150, .215, 0, math.pi / 2):
        lathe("chrome", lathe_ring, sides=36)
    box("chrome", -.02, .042, -.178, -.135, .125, .165, .004, 4)
    for k in (-.003, .025):
        rod("chrome", (k, -.165, .128), (k, -.165, .108), .0055)
    box("mirror", -.115, .115, -.185, -.128, .02, .045, .003); box("chrome", -.108, .108, -.195, -.128, .052, .058, .002); box("gloss", -.10, .10, -.180, -.13, .045, .052, 0)
    rod("gloss", (.09, -.137, .20), (.09, -.152, .20), .017); box("steel", -.1, .1, -.10, .16, .30, .306, .002)
# towel on its hook
unit("steel", 2.155, 2.165, .845, .872, 0, .004, 0); tube("steel", [U(2.16, .85, .003), U(2.16, .838, .02), U(2.16, .85, .026)], .0025)


def hanging(i, j):
    drop = j ** 1.05
    spread = .012 + .062 * min(1, drop * 2.4) ** .7
    a = (i - .5) * 2
    return Vector(U(2.16 + a * spread + .012 * drop * math.sin(3 * drop), .85 - drop * .50 * (1 - .10 * abs(a)), .024 + .016 * math.sin(a * 7.5 + 1.2 * drop) * min(1, drop * 3) + .005 * math.sin(a * 17)))


sheet_grid("towel", 60, 60, hanging)
# on top of the cupboards
with placed(*U(.25, 2.02, -.31), .06):
    box("wicker", -.20, .20, -.21, .21, 0, .20, .012, 4); box("wicker", -.21, .21, -.22, .22, .19, .345, .014, 4)
with placed(*U(2.62, 2.02, -.42), -.1):
    box("blackPlastic", -.16, .16, -.11, .11, 0, .10, .012, 4); box("blackPlastic", -.165, .165, -.115, .115, .09, .125, .01, 4)
with placed(*U(2.89, 2.02, -.42)):   # small pink figure
    lathe("pink", [(0, 0), (.035, .005), (.045, .04), (.03, .075), (0, .08)], rounded=4); lathe("pink", [(0, .065), (.03, .075), (.036, .10), (.024, .125), (0, .13)], rounded=4)
    for s in (-1, 1):
        lathe("pink", [(0, 0), (.011, .008), (.009, .024), (0, .03)], s * .022, 0, .118, 16, 3)

# ------------------------------------------------------------------ furniture
group("furniture")


chair(-2.07, 5.98, math.pi); chair(-2.57, 5.97, math.pi + .03); chair(-3.79, 5.97, math.pi - .03); chair(-4.29, 5.99, math.pi)
with placed(-3.18, 6.06, 0):   # table
    box("beech", -.36, .36, -.40, .40, .722, .745, .002)
    for s in (-1, 1):
        box("frameGrey", -.32, .32, s * .355 - .01, s * .355 + .01, .67, .722, .001); box("frameGrey", s * .315 - .01, s * .315 + .01, -.36, .36, .67, .722, .001)
        for t in (-1, 1):
            rod("frameGrey", (s * .325, t * .365, .02), (s * .325, t * .365, .722), .02); rod("blackPlastic", (s * .325, t * .365, 0), (s * .325, t * .365, .022), .022)
    group("props")
    with placed(.10, -.16, .745, .35):   # box of biscuits and small things
        box("red", -.055, .055, -.03, .03, 0, .13, .002); box("paper", -.056, .056, -.031, -.0295, .03, .085, 0); box("yellow", -.02, .03, -.0318, -.0305, .045, .07, 0)
    lathe("red", [(0, 0), (.03, 0), (.032, .004), (.032, .055), (.03, .058), (0, .058)], -.02, -.24, .745)
    with placed(-.12, -.1, .745, -.3):
        box("paper", -.07, .07, -.05, .05, 0, .008, .001)
    group("furniture")
# oak cabinet with a dark glass door; its front faces +x
with placed(X0 + .02, 6.28, 0, math.pi / 2):   # local -y is the front
    F = -.40
    box("oak", -.345, .345, F, -.0, .02, 1.285, .002); box("oak", -.365, .365, F - .025, 0, 1.285, 1.33, .003)
    box("oak", -.345, .345, F - .016, F, 1.135, 1.278, .002)                        # top panel
    box("oakY", -.345, -.262, F - .016, F, .795, 1.132, .002); box("oakY", .262, .345, F - .016, F, .795, 1.132, .002)
    box("darkGlass", -.262, .262, F - .009, F, .80, 1.13, 0)
    box("oak", -.345, .345, F - .016, F, .655, .792, .002); box("oak", -.345, .345, F - .016, F, .52, .652, .002)
    box("oak", -.345, .345, F - .016, F, .02, .14, .002); box("oak", -.345, -.25, F - .016, F, .142, .518, .002); box("oak", .25, .345, F - .016, F, .142, .518, .002); box("oak", -.25, .25, F - .010, F, .145, .515, .004)
    group("props")
    z = 1.33
    with placed(.03, -.21, z, .04):
        box("tray", -.26, .26, -.17, .17, 0, .008, .004)
        for s in (-1, 1):
            box("tray", -.26, .26, s * .166 - .004, s * .166 + .004, .004, .034, .003); box("tray", s * .256 - .004, s * .256 + .004, -.17, .17, .004, .034, .003)
        for k in range(9):
            lathe("china", [(0, 0), (.055, 0), (.066, .004), (.103, .015), (.104, .017), (.066, .008), (0, .005)], -.005, .02, .009 + k * .0085, 48)
        for i in range(3):
            for j in range(2):
                for k in range(2):
                    mug("china", -.205 + j * .082, .10 - i * .088, .009 + k * .082, 2.2 + i + j, .08, .036)
        for k in range(7):
            with placed(.165, .0, .012 + k * .0055, .25 + .02 * k):
                box("yellow", -.082, .082, -.082, .082, 0, .005, .0015)
    group("furniture")
# crate of bottles
group("props")
with placed(-4.80, 6.84, 0, .1):
    for s in (-1, 1):
        box("crate", -.15, .15, s * .125 - .006, s * .125 + .006, 0, .25, .003); box("crate", s * .145 - .006, s * .145 + .006, -.125, .125, 0, .25, .003)
        box("crate", -.155, .155, s * .128 - .008, s * .128 + .008, .235, .262, .004)
    box("crate", -.15, .15, -.125, .125, 0, .012, 0)
    for i in range(4):
        for j in range(3):
            p = (-.105 + i * .07, -.075 + j * .075, .012)
            lathe("bottleGreen", [(0, 0), (.029, 0), (.03, .15), (.024, .19), (.013, .23), (.013, .265)], *p, 20); lathe("china" if (i + j) % 3 else "capGreen", [(.0145, .262), (.0145, .275), (0, .277)], *p, 16)
# radiator and heating pipes behind the furniture
group("furniture")
box("radiator", -4.80, -4.02, 5.655, 5.665, .16, .86, .002); box("radiator", -4.80, -4.02, 5.70, 5.71, .16, .86, .002); box("radiator", -4.80, -4.02, 5.65, 5.715, .855, .868, .003)
for k in range(23):
    box("radiator", -4.785 + k * .0335, -4.768 + k * .0335, 5.708, 5.716, .19, .83, .003)
for x in (-4.93, -4.875):
    rod("radiator", (x, 5.65, 0), (x, 5.65, H), .013)
    lathe("radiator", [(.013, 0), (.019, .003), (.019, .02), (.013, .023)], x, 5.65, 1.15); lathe("radiator", [(.013, 0), (.019, .003), (.019, .02), (.013, .023)], x, 5.65, .92)
tube("radiator", [(-4.93, 5.65, .93), (-4.90, 5.67, .90), (-4.80, 5.68, .82)], .009); tube("radiator", [(-4.875, 5.65, .30), (-4.85, 5.67, .22), (-4.80, 5.68, .20)], .009)
# pictures, socket, switch
group("props")
with placed(-2.95, Y0, 1.62, math.pi):
    for s in (-1, 1):
        box("blackPlastic", -.43, .43, -.028, 0, s * .295 - .016, s * .295 + .016, .004, 3); box("blackPlastic", s * .414 - .016, s * .414 + .016, -.028, 0, -.311, .311, .004, 3)
    decal("map-frame", .85, .612, -.012)
with placed(X0, 6.38, 1.79, math.pi / 2):
    decal("note-meeting", .297, .21)
for x, z in ((-1.75, 1.08), (-2.0, .32)):
    with placed(x, Y0, z, math.pi):
        box("switch", -.041, .041, -.010, 0, -.041, .041, .003, 3); box("switch", -.028, .028, -.014, -.008, -.028, .028, .002)
