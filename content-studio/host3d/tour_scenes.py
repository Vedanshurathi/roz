"""Scene table for Avir's house tour (tour_engine.py). Times are seconds inside each scene; w(i) = start of word i of the
scene's voice line (from voice_lines.json, already offset by LEAD). Coordinates are villa metres (x east, y north, z up;
street at y≈-2.5, house front y≈8.2–9, pool y≈23–27, first floor z=3.9)."""
import math

ORDER = ['welcome', 'society', 'lawn', 'cars', 'suv_inside', 'smart_lock', 'foyer', 'living', 'lounge', 'dining', 'kitchen',
         'pool_jhoola', 'cabana', 'bridge', 'studio', 'bedroom', 'good_night', 'ending']
LEAD = {'living': 0.4, 'suv_inside': 0.25, 'smart_lock': 0.2}
LINE_OF = {}
FF = 3.9                    # first-floor level

HOUSE_LIGHTS = ['Living*', 'Chandelier*', 'Lounge*', 'Island*', 'Dining*', 'Bed*', 'Closet*', 'Studio*', 'Bridge*', 'Stair*', 'Foyer*',
                'Pool*', 'Deck*', 'Lantern*', 'Bollard*', 'FrontUp*', 'TreeUp*', 'GatePost*', 'Porch*', 'NameWash', 'Cabana*', 'Nook*',
                'Kitchen*', 'Guest*', 'Pooja*', 'Library*', 'Bath*', 'FF*', 'GF*', 'Entry*']
HOUSE_EMIT = ['StudioSlatLED', 'WardrobeWLED', 'WardrobeELED', 'LibraryLED', 'StudioDeskLED', 'StudioNeon', 'StudioShelfLED*', 'ClosetSpots',
              'BedSpots', 'BedCove', 'StudioSpots', 'LoungeSpots', 'FFSpotsW', 'PorchSpots', 'PoojaSunGlow', 'FoyerMirrorGlow']


def walk(t0, pts, speed=1.15, f0='move', f1='cam'):
    """waypoints -> root keys at walking speed; returns (keys, t_end)"""
    keys = [(t0, pts[0], f0)]; t = t0
    for i in range(1, len(pts)):
        d = math.dist(pts[i][:2], pts[i - 1][:2]); t += d / speed
        keys.append((t, pts[i], f1 if i == len(pts) - 1 else 'move'))
    return keys, t


def build(name, w, C, OB):
    end = w(-1) + 0.6          # roughly where the line ends
    S = {}
    if name == 'welcome':
        dur = end + 0.7; P = (5.3, -1.7)
        S = dict(root=[(0, P, 'cam')], lens=22, shake=0.45, lag=0.3,
                 cam=[dict(t=0, pos=(5.05, -4.4, 1.65), tgt='avir', lens=26), dict(t=w(4), pos=(5.0, -4.9, 1.75), tgt='avir', lens=26),
                      dict(t=w(11), pos=(6.4, -6.6, 5.5), tgt=(9.5, 4.0, 1.8), lens=24), dict(t=dur, pos=(8.6, -8.4, 12.5), tgt=(12.5, 10.0, 2.0), lens=24)],
                 acts=[dict(kind='wave', t0=w(0) - 0.15, t1=w(3) + 0.5), dict(kind='present', side='Left', t0=w(7), t1=w(10) + 0.5),
                       dict(kind='point', side='Right', at=(5.0, -6, 1.7), t0=w(12) - 0.1, t1=w(14) + 0.4)],
                 look=[(w(8), w(10) + 0.3, (12, 10, 3.5))], face=dict(smile=[(w(0), w(4)), (w(18), dur)]))
    elif name == 'society':
        keys, te = walk(0.15, [(-3.4, -1.5), (1.6, -1.5)], f1=(13, 12)); dur = end + 0.9
        keys += [(w(14) - 0.2, (1.6, -1.5), (13, 12)), (w(14) + 0.4, (1.6, -1.5), 'cam')]
        S = dict(root=keys, lens=22, shake=1.0,
                 cam=[dict(t=0, pos=('rel', 2.4, -1.9, 1.6), tgt='avir'), dict(t=w(12) - 0.3, pos=('rel', 2.4, -1.9, 1.6), tgt='avir'),
                      dict(t=w(14) + 0.3, pos=('rel', 2.6, -2.8, 1.62), tgt=(3.6, 3.0, 2.1), lens=20), dict(t=dur, pos=('rel', 2.6, -2.9, 1.62), tgt=(3.6, 3.0, 2.0), lens=20)],
                 acts=[dict(kind='present', side='Left', t0=w(4) - 0.1, t1=w(5) + 0.6), dict(kind='point', side='Left', at=(0, 140, 60), t0=w(8), t1=w(9) + 0.7),
                       dict(kind='point', side='Left', at=(12, 11, 3.5), t0=w(12) - 0.2, t1=w(15))],
                 look=[(w(8), w(9) + 0.5, (0, 140, 50)), (w(12) - 0.1, w(14), (12, 11, 3))], face=dict(smile=[(w(14), dur)]))
    elif name == 'lawn':
        keys, te = walk(0.1, [(5.3, 0.5), (5.3, 4.5), (6.3, 5.5)]); dur = end + 1.0
        S = dict(root=keys, lens=22, shake=1.0,
                 cam=[dict(t=0, pos=(8.0, 3.3, 1.7), tgt='avir', lens=20), dict(t=2.6, pos=(8.4, 3.0, 1.75), tgt='avir', lens=20),
                      dict(t=w(8), pos=(8.6, 3.2, 1.9), tgt=(7.6, 6.4, 0.8)), dict(t=dur, pos=(8.7, 3.4, 1.9), tgt=(7.6, 6.3, 0.85))], hide=['GateWalk'],
                 acts=[dict(kind='present', side='Left', t0=w(5), t1=w(6) + 0.6), dict(kind='point', side='Right', at=(9.5, 7.6, 0.3), t0=w(8), t1=w(10) + 0.7)],
                 look=[(w(8), w(10) + 0.4, (9.5, 7.6, 0.3))], face=dict(smile=[(w(15), dur)]))
    elif name == 'cars':
        keys, te = walk(0.2, [(12.6, 3.2), (16.1, 1.8)]); dur = end + 1.8; P = (16.1, 1.8)
        tap = w(15) + 0.15
        keys += [(w(13), P, 'cam'), (w(14), P, (19.5, 5.0)), (dur - 0.7, P, (19.5, 5.0)), (dur, P, 'cam')]
        S = dict(root=keys, lens=22, shake=0.8,
                 cam=[dict(t=0, pos=(17.4, -2.5, 1.55), tgt='avir'), dict(t=w(5), pos=(17.9, -3.0, 1.5), tgt=(16.6, 2.8, 1.25)),
                      dict(t=dur, pos=(18.3, -3.4, 1.45), tgt=(17.2, 3.4, 1.1))],
                 acts=[dict(kind='point', side='Left', at=(17.45, 4.5, 1.0), t0=w(6), t1=w(7) + 0.6),
                       dict(kind='point', side='Left', at=(20.9, 4.5, 1.3), t0=w(9), t1=w(10) + 0.7),
                       dict(kind='key', side='Right', at=(19.5, 4.5, 1.0), t0=w(11) - 0.3, t1=dur - 0.5, taps=[tap])],
                 ev=[('keypress', [tap]), ('flash', ['SedanHeadL*', 'SUV4x4HeadL*'], [tap + 0.1, tap + 0.55], 6.0),
                     ('emitflash', ['SedanDRL', 'SUV4x4DRL', 'SedanHead', 'SUV4x4Head', 'SedanTail', 'SUV4x4Tail'], [tap + 0.1, tap + 0.55], 5.0)],
                 face=dict(smile=[(w(11), dur)]))
        S['marks'] = [(tap, 'key', '🔑 Headlights ON')]; S['hide'] = ['GateDrive']
    elif name == 'suv_inside':
        dur = end + 0.8; seat = C('SUV4x4SeatDBase'); seat = (seat.x, seat.y + 0.05, seat.z + 0.08)
        wc = C('SUV4x4SteerRing') if 'SUV4x4SteerRing' in OB else None
        whl = [(wc.x + 0.17, wc.y + 0.02, wc.z), (wc.x - 0.17, wc.y + 0.02, wc.z)] if wc else [(seat[0] + 0.17, 4.75, 1.15), (seat[0] - 0.17, 4.75, 1.15)]
        scr = C('SUV4x4Screen') if 'SUV4x4Screen' in OB else (21.0, 4.7, 1.25)
        pas = C('SUV4x4SeatPBase') if 'SUV4x4SeatPBase' in OB else (21.3, 5.4, 0.6)
        S = dict(root=[(0, seat[:2], (seat[0], 0))], sit=[dict(t0=0, t1=dur + 1, seat=seat, face=(seat[0], 0))], lens=15, shake=0.3,
                 fill=[((seat[0] + 0.45, seat[1] - 0.7, 1.45), 35, (seat[0], seat[1], 1.35))],
                 cam=[dict(t=0, pos=(seat[0] + 0.82, seat[1] - 0.42, 1.08), tgt=('avir', -0.12)), dict(t=dur, pos=(seat[0] + 0.78, seat[1] - 0.48, 1.1), tgt=('avir', -0.12))],
                 acts=[dict(kind='wheel', side='Both', at=whl, t0=-1, t1=w(5) - 0.2, r=0.25),
                       dict(kind='reach', side='Left', at=(pas[0], pas[1], pas[2] + 0.12), t0=w(5) - 0.15, t1=w(6) + 0.5, taps=[w(5) + 0.2, w(6)]),
                       dict(kind='reach', side='Left', at=tuple(scr), t0=w(7) - 0.1, t1=w(8) + 0.8, taps=[w(8)]),
                       dict(kind='wheel', side='Both', at=whl, t0=w(9), t1=dur + 1, r=0.3)],
                 look=[(w(7) - 0.1, w(8) + 0.6, tuple(scr))], face=dict(smile=[(w(13), dur)]))
    elif name == 'smart_lock':
        P = (6.05, 8.0); tap = w(5) + 0.1; dur = end + 2.8
        k2, te = walk(w(8) + 1.0, [P, (5.3, 8.6), (5.3, 10.4)], f1='move')
        S = dict(root=[(0, P, 'cam'), (w(8) + 0.6, P, 'cam'), (w(8) + 1.0, P, (5.3, 10))] + k2, lens=22, shake=0.8,
                 cam=[dict(t=0, pos=(5.1, 5.3, 1.6), tgt='avir'), dict(t=tap, pos=(5.2, 5.6, 1.6), tgt=('avir', -0.25)),
                      dict(t=tap + 1.0, pos=(5.25, 6.0, 1.6), tgt=(5.4, 9.2, 1.5)), dict(t=dur, pos=(5.3, 7.3, 1.62), tgt=('avir', -0.2))],
                 acts=[dict(kind='phone', t0=w(3) - 0.4, t1=w(8) + 0.8, taps=[tap])],
                 look=[(w(5) - 0.3, tap + 0.5, (6.2, 7.6, 1.2)), (tap + 0.3, w(8) + 0.5, (5.5, 9.0, 1.4))],
                 ev=[('phonetap', [tap]), ('ring', tap + 0.2), ('door', tap + 0.6, 1.6, 95), ('light', ['Foyer*', 'Entry*'], tap + 0.7, 0.6, 0.15, 1.0)],
                 face=dict(smile=[(tap + 0.3, dur)]))
        S['marks'] = [(tap, 'tap', '🔓 Unlocked'), (tap + 0.6, 'whoosh', '')]
    elif name == 'foyer':
        k1, te = walk(0.1, [(5.3, 10.0), (4.0, 11.5)], f1=(2.9, 11.5)); dur = end + 1.0
        k2, te2 = walk(max(w(11), te + 1.9), [(4.0, 11.5), (4.9, 13.2)], f0='cam', f1=(3.9, 16.5))
        S = dict(root=k1 + [(te + 1.15, (4.0, 11.5), (2.9, 11.5)), (te + 1.7, (4.0, 11.5), 'cam')] + k2 + [(dur - 0.6, (4.9, 13.2), (3.9, 16.5)), (dur, (4.9, 13.2), 'cam')],
                 lens=22, shake=0.8,
                 cam=[dict(t=0, pos=(6.4, 12.9, 1.6), tgt='avir'), dict(t=w(11), pos=(6.4, 12.6, 1.6), tgt='avir'), dict(t=dur, pos=(6.3, 11.9, 1.62), tgt=('avir', 0.1))],
                 acts=[dict(kind='namaste', side='Both', t0=te, t1=te + 1.1), dict(kind='point', side='Left', at=(3.9, 16.5, 2.5), t0=w(13) - 0.1, t1=w(14) + 0.6),
                       dict(kind='point', side='Left', at=(3.9, 17.5, 5.0), t0=w(15), t1=w(17) + 0.4)],
                 look=[(te - 0.3, te + 1.2, (3.1, 11.5, 2.0)), (w(13), w(17), (3.9, 16.5, 3.0))], face=dict(smile=[(w(6), dur)]))
    elif name == 'living':
        P0, P1, P2 = (11.45, 13.05), (11.5, 13.9), (11.55, 14.62); click = w(18); dur = end + 1.8
        k1, te = walk(w(6), [P0, P1, P2], speed=1.0, f1=(13, 14.62))
        S = dict(root=[(0, P0, 'cam')] + k1 + [(te + 1.0, P2, (13, 14.62)), (te + 1.7, P2, 'cam')], lens=18, shake=0.9,
                 cam=[dict(t=0, pos=(9.0, 13.3, 1.62), tgt='avir'), dict(t=w(6), pos=(9.0, 13.3, 1.62), tgt='avir'),
                      dict(t=te + 0.2, pos=(9.4, 13.7, 1.62), tgt='avir'), dict(t=click - 0.2, pos=(9.3, 13.6, 1.62), tgt='avir'),
                      dict(t=click + 1.2, pos=(9.1, 13.4, 1.65), tgt=(11.15, 15.6, 1.95)), dict(t=w(22), pos=(9.1, 13.4, 1.65), tgt=(11.35, 15.3, 1.85)),
                      dict(t=dur, pos=(9.4, 13.7, 1.63), tgt=('avir', -0.1))],
                 acts=[dict(kind='present', side='Left', t0=w(2) - 0.1, t1=w(3) + 0.5),
                       dict(kind='hold', obj='Remote', side='Right', t0=te + 0.1, tg=te + 0.65, pose='chest', press=[click], bend=12, palm=True),
                       dict(kind='point', side='Left', at=(12.6, 16.8, 1.85), t0=w(22), t1=w(27) + 0.5)],
                 look=[(w(4), w(5) + 0.5, (10, 16.5, 6.5)), (te, te + 0.75, (12.0, 14.62, 0.85)), (click + 0.6, w(22) - 0.2, (12.6, 16.8, 1.85)),
                       (w(22), w(27) + 0.2, (12.6, 16.8, 1.85))],
                 ev=[('curtains', click + 0.12, 1.6), ('light', ['LivingFill', 'LivingWallWash', 'Chandelier*'], click + 0.25, 0.5, 0.12, 1.0),
                     ('tv', click + 0.5, 0), ('press', [click])],
                 face=dict(smile=[(click + 0.4, dur)], surprise=[(w(22) - 0.1, w(27) + 0.2)]))
        S['marks'] = [(click, 'click', ''), (click + 0.25, 'chime', '💡 Lights ON'), (click + 0.45, '', '🪟 Curtains OPEN'), (click + 0.6, '', '📺 TV ON')]
    elif name == 'lounge':
        k1, te = walk(0.1, [(9.8, 12.6), (12.05, 10.6)], f1=(13, 10.6)); dur = end + 1.4; P = (12.05, 10.6)
        tg = w(9) + 0.2
        S = dict(root=k1 + [(tg + 0.3, P, (13, 10.6)), (tg + 1.0, P, 'cam')], lens=22, shake=0.9,
                 cam=[dict(t=0, pos=(9.9, 9.5, 1.6), tgt='avir'), dict(t=dur, pos=(10.2, 9.55, 1.6), tgt=('avir', -0.25))],
                 acts=[dict(kind='hold', obj='TourBook', side='Right', t0=tg - 0.6, tg=tg, pose='show')],
                 look=[(tg - 0.7, tg + 0.2, (12.6, 10.62, 1.28))], face=dict(smile=[(w(7), dur)]))
    elif name == 'dining':
        k1, te = walk(0.1, [(14.35, 14.4), (14.35, 16.8)]); dur = end + 0.9
        S = dict(root=k1, lens=22, shake=0.9,
                 cam=[dict(t=0, pos=(16.8, 18.55, 1.6), tgt='avir'), dict(t=dur, pos=(16.6, 18.5, 1.6), tgt='avir')],
                 acts=[dict(kind='point', side='Right', at=(15.6, 16.2, 0.8), t0=w(1) - 0.2, t1=w(4) + 0.4),
                       dict(kind='reach', side='Right', at=(15.15, 16.7, 0.8), t0=w(10) - 0.4, t1=w(11) + 0.6, taps=[w(10) + 0.1], bend=10)],
                 look=[(w(10) - 0.3, w(10) + 0.4, (15.2, 16.7, 0.8))], face=dict(smile=[(w(5), dur)]))
    elif name == 'kitchen':
        k1, te = walk(0.1, [(14.3, 12.95), (16.95, 12.95)], f1=(17, 11)); dur = end + 1.4; P = (16.95, 12.95)
        tg = w(8) + 0.1
        S = dict(root=k1 + [(tg + 0.2, P, (17, 11)), (tg + 0.8, P, 'cam')], lens=22, shake=0.9,
                 cam=[dict(t=0, pos=(15.6, 9.7, 1.65), tgt='avir'), dict(t=te, pos=(16.1, 9.75, 1.7), tgt=('avir', -0.2), lens=26), dict(t=dur, pos=(16.4, 9.85, 1.7), tgt=('avir', -0.2), lens=30)],
                 acts=[dict(kind='present', side='Right', t0=w(1) - 0.1, t1=w(2) + 0.5),
                       dict(kind='hold', obj='TourMug', side='Right', t0=tg - 0.55, tg=tg, pose='show', upright=True, bend=10)],
                 look=[(tg - 0.6, tg + 0.1, (17.0, 12.22, 0.95))], face=dict(smile=[(w(7), dur)]))
    elif name == 'pool_jhoola':
        P = (12.2, 21.6); tap = w(10) + 0.3; cut = tap + 1.3; dur = end + 3.4
        seat = (15.6, 20.3, 0.62)
        S = dict(root=[(0, P, 'cam')], sit=[dict(t0=cut, t1=dur + 1, seat=seat, face=(15.6, 26), swing=True)], lens=22, shake=0.8,
                 cam=[dict(t=0, pos=(9.6, 20.0, 1.6), tgt='avir'), dict(t=cut - 0.01, pos=(9.75, 20.1, 1.6), tgt='avir'),
                      dict(t=cut, pos=(13.2, 22.5, 1.25), tgt='avir', lens=24), dict(t=dur, pos=(13.5, 22.4, 1.3), tgt='avir', lens=24)],
                 cuts=[cut],
                 acts=[dict(kind='present', side='Right', t0=w(5) - 0.2, t1=w(6) + 0.4), dict(kind='point', side='Left', at=(15.6, 20.3, 0.9), t0=w(7), t1=w(8) + 0.6),
                       dict(kind='phone', t0=w(9) - 0.4, t1=tap + 0.9, taps=[tap]), dict(kind='wave', t0=cut + 0.9, t1=cut + 2.3)],
                 ev=[('phonetap', [tap]), ('light', ['PoolL*', 'PoolGlow', 'DeckDown', 'Lantern*', 'Bollard*'], tap + 0.15, 0.6, 0.06, 1.0, 0.03, (12, 22, 0)),
                     ('emit', ['PoolWater', 'PoolWalls', 'PoolBed', 'PoolCoping'], tap + 0.15, 0.6, 0.05, 1.0), ('swing', cut, 6, 3.2)],
                 look=[(w(9), tap + 0.3, (12.3, 21.4, 1.1)), (tap + 0.2, cut - 0.1, (14, 25, 0))], face=dict(smile=[(tap + 0.3, dur)]))
        S['marks'] = [(tap, 'tap', ''), (tap + 0.2, 'chime', '💧 Pool lights ON'), (cut, 'whoosh', '')]
    elif name == 'cabana':
        P = (6.9, 26.4); tap = w(2) + 0.15; dur = end + 1.9
        S = dict(root=[(0, P, 'cam')], lens=22, shake=0.8,
                 cam=[dict(t=0, pos=(8.15, 24.25, 1.5), tgt=(6.7, 25.9, 1.2)), dict(t=dur, pos=(8.2, 24.1, 1.45), tgt=(6.5, 25.7, 0.9))],
                 acts=[dict(kind='phone', t0=-0.5, t1=tap + 0.7, taps=[tap]), dict(kind='present', side='Right', t0=w(6), t1=w(10) + 0.5)],
                 ev=[('phonetap', [tap]), ('fire',), ('scale', 'FireTableFlames', tap + 0.15, 0.6, 0.02, 1.1), ('emit', ['FireTableFlames'], tap + 0.15, 0.6, 0.3, 0.3), ('light', ['FireTableL'], tap + 0.15, 0.5, 0.0, 1.0),
                     ('light', ['CabanaDown'], tap + 0.3, 0.6, 0.2, 1.0)],
                 look=[(tap + 0.1, tap + 1.4, (6.1, 25.5, 0.5))], face=dict(smile=[(tap + 0.4, dur)]))
        S['marks'] = [(tap, 'tap', ''), (tap + 0.2, 'fire', '🔥 Fire table ON')]
    elif name == 'bridge':
        k1, te = walk(0.05, [(6.2, 14.6, FF), (6.4, 13.1, FF), (9.6, 13.05, FF)], speed=1.2, f1=(9.6, 16)); dur = end + 1.0
        S = dict(root=k1, lens=20, shake=0.9,
                 cam=[dict(t=0, pos=(12.4, 12.95, FF + 1.6), tgt='avir'), dict(t=w(6) - 0.2, pos=(12.3, 12.95, FF + 1.6), tgt='avir'),
                      dict(t=dur, pos=(12.4, 12.8, FF + 1.75), tgt=(10.3, 14.6, 4.3))],
                 acts=[dict(kind='point', side='Left', at=(10.5, 16.5, 1.0), t0=w(8), t1=w(12) + 0.5)],
                 look=[(w(6), dur + 1, (10.2, 16.5, 1.0))], ev=[('tv', -10.0, 300)], face=dict(smile=[(w(4), dur)]), hide=['StudioDoor'])
    elif name == 'studio':
        k1, te = walk(0.05, [(9.9, 12.45, FF), (10.3, 11.2, FF)], f1=(10, 8.4)); tap = w(4) + 0.1; cut = w(6) - 0.15; dur = end + 1.6
        seat = (10.0, 10.95, 4.42)
        S = dict(root=k1, sit=[dict(t0=cut, t1=dur + 1, seat=seat, face=(10.0, 5.0))], lens=20, shake=0.8, cuts=[cut], hide=['StudioDoor', 'NeonSign'],
                 cam=[dict(t=0, pos=(9.9, 13.35, FF + 1.6), tgt=(10.1, 9.5, FF + 1.45)), dict(t=tap - 0.2, pos=(9.9, 13.25, FF + 1.6), tgt=(10.1, 9.5, FF + 1.5)),
                      dict(t=tap + 0.6, pos=(9.9, 13.15, FF + 1.62), tgt=(10.0, 8.6, FF + 1.9)), dict(t=cut - 0.01, pos=(9.9, 13.1, FF + 1.62), tgt=(10.0, 8.6, FF + 1.9)),
                      dict(t=cut, pos=(11.8, 9.05, FF + 1.35), tgt='avir', lens=24), dict(t=dur, pos=(11.7, 9.15, FF + 1.35), tgt='avir', lens=24)],
                 acts=[dict(kind='phone', t0=0.5, t1=tap + 0.7, taps=[tap]), dict(kind='wave', t0=w(8) - 0.2, t1=w(11) + 0.3),
                       dict(kind='point', side='Left', at=(11.7, 9.1, FF + 1.2), t0=w(12), t1=dur + 1)],
                 ev=[('phonetap', [tap]), ('light', ['StudioKey', 'StudioFill', 'StudioSlatGraze', 'StudioLampL', 'StudioNeonL'], tap + 0.15, 0.5, 0.04, 1.0),
                     ('emit', ['StudioNeon', 'StudioSlatLED', 'StudioShelfLED*', 'StudioDeskLED', 'StudioMonitorScreen', 'StudioSpots'], tap + 0.1, 0.35, 0.02, 1.0, 0.05, (10, 8.5, 6))],
                 face=dict(smile=[(tap + 0.3, dur)]))
        S['marks'] = [(tap, 'tap', ''), (tap + 0.15, 'chime', '🎬 Studio ON'), (cut, 'whoosh', '')]
    elif name == 'bedroom':
        k1, te = walk(0.5, [(15.0, 15.0, FF), (14.25, 14.0, FF), (14.7, 12.6, FF)], speed=1.25); tap = te + 0.25; dur = end + 1.4
        S = dict(root=[(0, (15.0, 15.0, FF), 'cam')] + k1[1:], lens=20, shake=0.9,
                 cam=[dict(t=0, pos=(20.4, 17.8, FF + 1.65), tgt=(16.4, 15.0, FF + 0.9)), dict(t=0.9, pos=(20.2, 17.7, FF + 1.65), tgt=(16.2, 15.0, FF + 1.0)),
                      dict(t=te - 0.9, pos=(14.1, 16.0, FF + 1.6), tgt='avir'),
                      dict(t=te + 0.3, pos=(14.05, 14.35, FF + 1.6), tgt=('avir', -0.1)), dict(t=dur, pos=(14.05, 14.25, FF + 1.62), tgt=(15.1, 11.0, FF + 1.3))],
                 acts=[dict(kind='point', side='Right', at=(18.0, 14.8, FF + 0.4), t0=w(1) - 0.1, t1=w(2) + 0.5), dict(kind='phone', t0=te - 0.3, t1=tap + 0.7, taps=[tap]),
                       dict(kind='present', side='Left', t0=w(8), t1=w(10) + 0.6)],
                 ev=[('phonetap', [tap]), ('emit', ['WardrobeWLED'], tap + 0.15, 0.3, 0.03, 2.5), ('emit', ['WardrobeELED'], tap + 0.5, 0.3, 0.03, 2.5),
                     ('emit', ['ClosetSpots'], tap + 0.85, 0.3, 0.03, 1.0), ('light', ['ClosetFill'], tap + 0.85, 0.4, 0.06, 1.8)],
                 face=dict(smile=[(w(8), dur)]))
        S['marks'] = [(tap, 'tap', ''), (tap + 0.2, 'chime', '👕 Closet lights ON')]
    elif name == 'good_night':
        P = (17.5, 20.1, FF); tap = w(6) + 0.1; dur = end + 4.6
        S = dict(root=[(0, P, 'cam')], lens=24, shake=0.35, lag=0.3,
                 fill=[((17.3, 22.4, FF + 2.0), 480, (17.5, 20.1, FF + 1.4))],
                 cam=[dict(t=0, pos=(17.2, 23.4, FF + 1.6), tgt=('avir', -0.25)), dict(t=tap + 0.3, pos=(17.1, 24.2, FF + 1.8), tgt=('avir', -0.3)),
                      dict(t=dur, pos=(13.5, 46.0, 17.0), tgt=(13.0, 14.0, 2.5), lens=22)],
                 acts=[dict(kind='phone', t0=w(3), t1=tap + 1.0, taps=[tap]), dict(kind='wave', t0=tap + 1.4, t1=dur + 1)],
                 ev=[('phonetap', [tap]), ('world', 0, 1, 0.3, 0.3), ('light', HOUSE_LIGHTS, tap + 0.2, 0.45, 0.04, 1.0, 0.07, (17.5, 20, 4.5)),
                     ('emit', HOUSE_EMIT, tap + 0.2, 0.4, 0.03, 1.0, 0.07, (17.5, 20, 4.5)), ('tv', tap + 0.6, 0)],
                 face=dict(smile=[(tap + 0.3, dur)], surprise=[(tap + 0.5, tap + 1.6)]))
        S['marks'] = [(tap, 'tap', ''), (tap + 0.2, 'impact', '🌙 GOOD NIGHT MODE')]
    elif name == 'ending':
        P = (17.5, 20.1, FF); dur = end + 1.2
        S = dict(root=[(0, P, 'cam')], lens=24, shake=0.35, lag=0.3,
                 fill=[((17.3, 22.4, FF + 2.0), 480, (17.5, 20.1, FF + 1.4))],
                 cam=[dict(t=0, pos=(17.3, 23.2, FF + 1.6), tgt=('avir', -0.25)), dict(t=dur, pos=(17.45, 22.5, FF + 1.55), tgt=('avir', -0.25))],
                 acts=[dict(kind='present', side='Left', t0=w(0) - 0.1, t1=w(2) + 0.3), dict(kind='point', side='Right', at=(17.3, 23.3, FF + 1.1), t0=w(9) - 0.1, t1=w(10) + 0.5),
                       dict(kind='present', side='Right', t0=w(13), t1=w(19) + 0.2), dict(kind='point', side='Right', at=(17.3, 23.3, FF + 0.9), t0=w(20) - 0.1, t1=w(21) + 0.5),
                       dict(kind='point', side='Left', at=(19.5, 5.0, 1.0), t0=w(27), t1=w(30) + 0.3), dict(kind='wave', t0=w(30) + 0.4, t1=dur + 1)],
                 look=[(w(27), w(29), (19.5, 5.0, 1.0))], ev=[('world', 0, 1, 0.3, 0.3), ('tv', -10.0, 600)],
                 face=dict(smile=[(0, dur)]))
    S['dur'] = dur
    return S
