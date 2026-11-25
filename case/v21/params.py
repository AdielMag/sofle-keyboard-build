"""Sofle V21 - every stack, clearance and fastener constant (case frame = V20 case frame, mm, z = desk)."""

# ---- vertical stack ------------------------------------------------------------------------------------------
FLOOR = 2.0                 # general floor thickness
BAT_FLOOR = 1.2             # floor under the battery (bay is a 0.8 mm recess in the floor)
BAT_T = 6.0                 # 603040 nominal thickness (envelope +0.2 in the check)
SOCKET_H = 1.85             # Kailh hot-swap socket below the PCB
SOCKET_GAP = 0.4            # nominal battery top -> socket bottom
PCB_BOT = BAT_FLOOR + BAT_T + SOCKET_GAP + SOCKET_H      # 9.45
PCB_T = 1.6
PCB_TOP = PCB_BOT + PCB_T                                # 11.05
PLATE_T = 1.8
PLATE_TOP = PCB_TOP + 5.0                                # 16.05 (MX: plate top 5.0 above PCB top)
PLATE_BOT = PLATE_TOP - PLATE_T                          # 14.25
CAP_TOP = PLATE_TOP + 10.2                               # 26.25 (V20: 32.72 - 22.52)
COVER_DROP = 1.0                                         # trackpad cover is this much lower than the keycap tops (user)
COVER_TOP = CAP_TOP - COVER_DROP                         # 25.25
DZ = PCB_BOT - 15.92                                     # shift of everything above the PCB vs V20 (-6.47)

# ---- walls -----------------------------------------------------------------------------------------------------
LIP = 1.0                   # wall top above the plate top (decision 1)
WALL_TOP = PLATE_TOP + LIP  # 17.05
WALL = 2.2                  # wall thickness above the plate
LEDGE = 2.0                 # max width of the plate support ledge (wall below the plate is WALL + LEDGE where room)
MIN_WALL = 1.2              # never thinner than this anywhere
PCB_GAP = 0.4               # PCB edge -> wall
PLATE_GAP = 0.25            # plate/lid edge -> wall (each side)
TOP_R = 1.0                 # outer top edge round
BOT_CH = 0.4                # bottom outer chamfer (elephant foot)

# ---- stands, strips, battery --------------------------------------------------------------------------------
POCKETS = {'left': [(64.9, 20.9, 130.5, 41.5), (64.9, 85.9, 130.5, 106.5)],      # nominal pocket + half-sphere finger scoops
           'right': [(51.9, 20.9, 117.5, 41.5), (51.9, 85.9, 117.5, 106.5)]}
POCKET_D, POCKET_ROOF, POCKET_R, BLOCK_M = 6.4, 1.2, 0.8, 1.2
STRIPS = {'left': (5.6, 40.2, 13.6, 94.3), 'right': (168.8, 40.2, 176.8, 94.3)}   # silicone strip recesses (V20)
STRIP_D = 0.6
BATTERY = {'left': (56.0, 43.7, 86.0, 83.7),     # 30 x 40, between the two stand pockets (gap y 41.5..85.9)
           'right': (5.0, 53.7, 35.0, 93.7)}     # in the trackpad wing, clear of the reset button
BAT_CLR, BAT_RING_W, BAT_RING_TOP = 0.5, 1.2, 6.0
BAT_WIRE_GAP = {'left': (70.0, 84.5), 'right': (18.0, 34.5)}   # wire pass-through opening in the +Y wall of the battery ring
RSW1_KEEPOUT_X = 38.0       # right: nothing of the battery or bay at x > this (RSW1 pins x 42.0, y 71.0 / 77.5)

# ---- fasteners -------------------------------------------------------------------------------------------------
BOSS_R = 3.5                # OD 7.0 boss under the PCB
INSERT_R = 1.6              # d3.2 pilot (V20 print-tested)
INSERT_DEPTH = 3.6          # 3 mm insert; 3.2 where a stand pocket is underneath
INSERT_DEPTH_POCKET = 3.2
TUBE_R_MAX = 2.5            # spacer ring flange radius (limited per screw by the switch bodies)
SPIGOT_R, SPIGOT_H = 1.9, PCB_T + 0.02   # ring spigot through the d4.1 PCB hole onto the boss/insert: clamp load bypasses the PCB (PCB is trapped, not squeezed)
LEDGE_DROP = 0.1            # ledge top below the plate underside: the spacer rings set the clamp height, not the ledge
BORE_R = 1.2                # d2.4 screw clearance through plate + tube
CBORE_R, CBORE_D = 1.95, 1.2 # d3.9 x 1.2 counterbore for an M2 button head (ISO 7380: dk 3.5, k 1.3; M2x8 then engages 2.6 mm)
SCREWS = {'left': ['TH3', 'TH4', 'TH5', 'TH6', 'TH7'],
          'right': ['TH3', 'TH4', 'TH5', 'TH6']}      # right TH7 sits at the cover edge: support boss + tube only
SUPPORT_ONLY = {'left': [], 'right': ['TH7']}

# ---- keyplate ----------------------------------------------------------------------------------------------------
SW_HOLE = 14.15             # V20 switch cut-out
SW_RELIEF, SW_RELIEF_D = 17.0, 0.4   # V20 underside relief (1.4 mm seat, print-tested)
CAP = 18.2                  # conservative keycap base
CAP_GAP_TP = 1.5            # trackpad cover -> keycap (user)

# ---- right trackpad cover & wing fixing (bottom shell tunnels) ----------------------------------------------------
TP_ENV = (6.0, 41.2, 55.0, 106.2)    # TPS65 65 x 49 footprint (V20 clearance)
TP_STACK = 2.233                     # module + adhesive, max
SKIN = 2.0
LID_T = 2.5                          # lid thickness away from the sensor
TP_WELL = 1.5                        # locating well depth around the module
TP_WELL_GROW = 1.0                   # well is this much bigger than the module envelope on every side (easier to drop the sensor in)
COVER_WALL = 2.0
COVER_FRONT_Y = 33.24                # V20 cover front edge (thumb side)
COVER_KEY_X = 61.89                  # = 72.49 - 9.1 - 1.5 (SW1/SW7 cap base + 1.5)
MCU_ZONE = (42.4, 81.0)              # right controller notch x0, y0 (to the back wall / cover edge)
WING_SCREWS = [(6.0, 39.0), (6.0, 108.0), (30.5, 39.0), (30.5, 108.0)]   # 4 screw positions from bottom shell
POSTS = WING_SCREWS                  # backwards-compatible alias
TUNNEL_R = 2.25                      # d4.5 mm access tunnel from case underside for screw & driver bit
TUNNEL_SHELF_Z = 13.25               # screw head seats at z 13.25 (1.0 mm shelf below PLATE_BOT 14.25)
TUNNEL_PILLAR_R = 4.0                # OD 8.0 mm solid pillar in case around tunnel
POST_R = 2.7                         # OD 5.4 mm post in cover (wall to outside 1.1 mm)
POST_INSERT_DEPTH = 3.8              # M2 insert pilot d3.2 in cover post
FRAME_W = 5.0                        # keyplate frame width under the cover walls (beefy 5.0 mm rim)
WING_PAD_R = 4.2                     # keyplate pad around each wing screw (OD 8.4 mm)

# ---- left OLED / controller hood (V20 round 18 positions, z shifted) -----------------------------------------------
HOOD_X0 = 119.23                     # key-side outer face (cap gap 0.20 to an 18.2 cap, as V20)
HOOD_Y0, HOOD_Y0_IN = 69.65, 71.25   # low-y end wall outer / inner
HOOD_LID_BOT = PCB_TOP + 13.0        # OLED module top PCB+12.5, +0.5
HOOD_TOP = HOOD_LID_BOT + 2.0        # 26.05 (-0.2 vs caps, as V20)
HOOD_R = 2.4
HOOD_KEY_STEPS = ((0.0, 120.1), (4.2, 120.3), (6.7, 121.4))   # (keyplate-local z from, inner face x) - V20 KEY_STEPS
HOOD_SLOT_X0 = 119.93
OLED_WIN = (126.8, 135.0, 81.0, 106.8, 0.8)
ENC_C = (130.427, 47.245)
ENC_WIN = (12.8, 12.4)
KNOB_BOX = (120.9, 38.8, 139.9, 55.6, 2.5)    # knob cover outline (V20 round 6)
KNOB_TOP_L, KNOB_UNDER_L, KNOB_HOLE_R = 5.8, 4.2, 4.0   # keyplate-local z

# ---- USB-C / power switch slots in the back wall (V20 tuned x, z shifted by DZ) ------------------------------------
# one rounded slot per half from just above the PCB bottom (power switch) to the top of the USB-C window
USB_SLOT = {'right': (48.79, 58.79, 16.0 + DZ, 24.8 + DZ),
            'left': (124.19, 137.60, 16.0 + DZ, 28.14 + DZ)}
USB_SLOT_R = 0.5

# ---- edge snap fingers (plate edge -> groove in the case wall) ---------------------------------------------------------
SNAP_L, SNAP_W, SNAP_SLOT = 12.0, 1.2, 0.8   # finger length / width / slot kerf (in-plane cantilever cut from the plate)
SNAP_NUB_L, SNAP_NUB_END = 3.0, 1.0          # nub length along the edge, set back from the finger tip
SNAP_OUT = 0.85                              # nub protrusion past the plate edge (0.25 gap + 0.60 into the groove)
SNAP_ZA, SNAP_LEADIN, SNAP_TIP, SNAP_LIFT_DEG = 0.20, 0.64, 0.30, 30.0   # plate-local z of nub root bottom; z rise of the 37 deg lead-in; tip flat; lift face slope
SNAP_CLR = 0.15                              # groove clearance around the nub
SNAP_PITCH = 38.0                            # target spacing between fingers along the edge (mm of arc)
SNAP_KEEP = 0.8                              # slot clearance to switch relief / counterbore / other plate features
SNAP_MIN_WALL = 1.4                          # wall left outside the groove bottom
SNAP_ZONE_GAP = 3.0                          # stay this far from the hood / cover zone

POCKET_SCOOP_R = 6.4                # radius of half-sphere finger scoops at pocket ends
