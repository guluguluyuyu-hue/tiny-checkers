# Checkers engine in plain Python: negamax alpha-beta, transposition
# table, capture-only quiescence, iterative deepening on a fixed node
# budget (never a clock), so replays match.
import json, os
from http.client import HTTPConnection
from urllib.parse import urlparse
U = urlparse(os.environ["MAKEFUN_ENV_URL"])

def post(path, body):
  h = HTTPConnection(U.hostname, U.port)
  h.request("POST", path, json.dumps(body))
  return json.loads(h.getresponse().read())

# Board: the 32 dark squares rank by rank from Black's side; 1/2 =
# black man/king, 5/6 = white man/king, 0 = empty. ST/JU: one/two-step
# landings per square+direction; NM: names; MV/KV: values (white: 31-i).
ST, NM, MV, KV = [], [], [], []
DR = [0, (0,1), (0,1,2,3), 0, 0, (2,3), (0,1,2,3)]
CR = lambda p, t: p&3 == 1 and (t >= 28 if p < 3 else t < 4)
for s in range(32):
  r, f = s//4, (s%4)*2 + (s//4)%2
  NM.append("abcdefgh"[f] + str(r+1))
  MV.append(100+5*r+(2*(r == 6) + 6*(r == 0))+(4 if 1 < r < 6 and 1 < f < 6 else 0)-(3 if f%7 == 0 else 0))
  KV.append(186-abs(2*f-7)-abs(2*r-7))
  for dr, df in ((1,-1), (1,1), (-1,-1), (-1,1)):
    r1, f1 = r+dr, f+df
    ST.append(r1*4 + f1//2 if 0 <= r1 < 8 and 0 <= f1 < 8 else -1)
JU = [ST[t*4 + i%4] if t >= 0 else -1 for i, t in enumerate(ST)]

def jumps(b, s, p, path, caps):
  out = []
  for d in DR[p]:
    land, mid = JU[s*4+d], ST[s*4+d]
    if land < 0 or b[land] or not b[mid] or b[mid]>>2 == p>>2: continue
    q, b[mid] = b[mid], 0
    path.append(land); caps.append(mid)
    if CR(p, land):
      out.append((tuple(path), tuple(caps), True))
    else:
      out += jumps(b, land, p, path, caps)
    path.pop(); caps.pop()
    b[mid] = q
  if not out and caps: out.append((tuple(path), tuple(caps), False))
  return out

def moves(b, side):
  # Captures are compulsory: if any jump exists, only jumps are legal.
  caps, steps = [], []
  for s in range(32):
    p = b[s]
    if p and p>>2 == side:
      b[s] = 0
      caps += jumps(b, s, p, [s], [])
      b[s] = p
      for d in DR[p]:
        t = ST[s*4+d]
        if t >= 0 and not b[t]:
          steps.append(((s, t), (), CR(p, t)))
  return caps or steps

def score(b):
  s = sum((KV if p&3 == 2 else MV)[i] if p < 3 else -(KV if p&3 == 2 else MV)[31-i] for i, p in enumerate(b) if p)
  return s + s*(b.count(0) - 8)//80

TT, N, BUD, BM = {}, 0, 0, None

def search(b, side, depth, a, be, ply, quiet):
  global N, BM
  if quiet >= 40: return 0
  N += 1
  if N > BUD: return 0
  key = bytes(b + [side])
  ent = TT.get(key)
  if ent and ply and ent[0] >= depth and (ent[2] == 0 or ent[2] == 1 and ent[1] >= be or ent[2] == 2 and ent[1] <= a):
    return ent[1]
  ms = moves(b, side)
  if not ms: return -9999 + ply
  if depth <= 0 and not ms[0][1]:
    return (1 - 2*side) * score(b)
  ms.sort(key=lambda m: (ent and m == ent[3], sum(b[c]&3 for c in m[1]), m[2]), reverse=True)
  best, bm, a0 = -10000, None, a
  for m in ms:
    nb = b[:]  # play m on a copy
    p = nb[m[0][0]]
    for c in m[1]: nb[c] = 0
    nb[m[0][0]], nb[m[0][-1]] = 0, p + 1 if m[2] else p
    v = -search(nb, side^1, depth-1, -be, -a, ply+1, 0 if m[1] else quiet+1)
    if N > BUD: return 0
    if v > best: best, bm = v, m
    a = max(a, v)
    if a >= be: break
  if N <= BUD:
    TT[key] = (depth, best, 1 if best >= be else 2 if best <= a0 else 0, bm)
    if ply == 0: BM = bm
  return best

def choose(b, side, quiet):
  global N, BUD, BM
  ms = moves(b, side)
  if len(ms) == 1: return "".join(NM[s] for s in ms[0][0])
  n = 32 - b.count(0)
  BUD = (15600, 6500, 2600, 1500)[(n > 6) + (n > 10) + (n > 19)]
  N, BM = 0, ms[0]
  for depth in range(1, 60):
    search(b, side, depth, -10000, 10000, 0, quiet)
    if N > BUD: break
  return "".join(NM[s] for s in BM[0])

while True:
  g = post("/game", {})
  if g["status"] == "done": break
  while g["status"] == "your_move":
    f = g["position"].split()
    b = [".bB..wW".index(c) for c in f[0]]
    try:
      mv = choose(b, f[1] != "b", int(f[2]))
    except:
      mv = g["legal_moves"][0]
    g = post("/move", {"game": g["game"], "move": mv})
