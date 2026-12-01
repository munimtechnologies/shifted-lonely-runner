# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19y2: calibrated deletion descent from structured shifted Lonely Runner certificates
(pre-registered in PREREG_rules_am.md; follows route 19y, RESULTS_rules_al.md).

Route 19y (probe Y1) re-annealed the shifts of the 79-runner certificate after deleting one runner,
but its annealer failed its own sanity test: at beta = 8 a heat-bath draw over K = 25920 grid
shifts throws away a runner that alone covers one small gap (exp(8) is far below 25920). This
module keeps the scoring of probe_y_lib.py and changes the search:

* beta runs from 14 to 140 (above ln K = 10.2), the last 25% is greedy;
* with probability 0.7 the moved runner is one that borders a current gap (its arc ends where a
  gap starts, or starts where it ends);
* if the best cost has not improved for a while, the search returns to the best configuration
  and re-draws the shifts of two random runners (a kick);
* starts: the BEST78 configuration of probe Y1, single deletions, a "delete two, add one" start,
  and (probe Y3) Callens's 63-runner certificate (Zenodo 10.5281/zenodo.24051700, CC BY 4.0),
  fetched at run time and checked exactly before use, toward n = 62.

Every float cover is re-checked in exact rational arithmetic before anything is reported.
"""
import hashlib
import io
import json
import math
import random
import tarfile
import time
import traceback
import urllib.request
from fractions import Fraction as F

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None

K = 25920  # grid of shifts j/K; 2^6 3^4 5 for the 79-runner certificate
TOL = 1e-12


def set_K(k):
    global K
    K = int(k)


# The published 79-runner certificate (cover_n079.json, CC BY 4.0), speeds and shifts.
CERT79 = [
    (2, "0"), (3, "1/4"), (5, "83/324"), (6, "0"), (8, "80/81"), (9, "1/4"), (10, "0"),
    (12, "41/81"), (14, "0"), (15, "1/4"), (18, "0"), (22, "0"), (24, "41/81"), (26, "0"),
    (28, "0"), (30, "0"), (32, "53/54"), (34, "0"), (36, "0"), (38, "0"), (42, "0"), (44, "0"),
    (45, "1/4"), (46, "0"), (48, "41/81"), (50, "0"), (52, "0"), (54, "0"), (56, "0"), (58, "0"),
    (60, "41/81"), (62, "0"), (64, "0"), (66, "0"), (68, "0"), (70, "0"), (72, "0"), (74, "0"),
    (76, "0"), (78, "0"), (80, "80/81"), (82, "0"), (84, "0"), (86, "0"), (88, "0"), (90, "0"),
    (92, "0"), (94, "0"), (98, "0"), (100, "0"), (102, "0"), (104, "0"), (106, "0"), (108, "0"),
    (110, "0"), (112, "0"), (114, "0"), (116, "0"), (118, "0"), (122, "0"), (124, "0"),
    (126, "0"), (128, "0"), (130, "0"), (132, "0"), (134, "0"), (136, "0"), (138, "0"),
    (140, "0"), (142, "0"), (144, "0"), (146, "0"), (148, "0"), (150, "0"), (152, "0"),
    (154, "0"), (156, "0"), (158, "0"), (160, "1/81"),
]

# BEST78 line of probe Y1 (RESULTS_rules_al.md): 78 runners, shifts j/25920, 4 components at 1/79.
BEST78_Y1 = (
    "2:25915 5:6726 6:7 8:25575 9:19825 10:25915 12:13119 14:25914 15:6397 18:25906 22:25911 "
    "24:13103 26:25903 28:25900 30:25908 32:25464 34:25911 36:25822 38:25913 42:25893 44:25918 "
    "45:6589 46:25909 48:13110 50:25909 52:2 54:0 56:11 58:6 60:13136 62:25907 64:25916 66:25891 "
    "68:25917 70:25891 72:25880 74:25892 76:25879 78:25881 80:25564 82:25864 84:25837 86:25853 "
    "88:25876 90:25883 92:25867 94:25876 98:0 100:25913 102:7 104:25910 106:20 108:15 110:23 "
    "112:25872 114:25889 116:25848 118:5 122:25885 124:25848 126:25853 128:25887 130:25898 "
    "132:25833 134:25813 136:25872 138:25880 140:25902 142:25870 144:16 146:25817 148:25865 "
    "150:25867 152:17 154:25812 156:25728 158:25794 160:195"
)

CALLENS_URL = "https://zenodo.org/records/24051700/files/slr_ext_n63_2026-10-25.tar.gz?download=1"
CALLENS_MEMBER = "data/certificates/cert_n063.json"
CALLENS_SHA256 = "9ee9c38fd930f77034a2e1839347108f7206c1d11af7bc30b66e3daff3de78e9"


def parse_runners(s):
    out = []
    for x in s.split():
        a, b = x.split(":")
        out.append((int(a), int(b)))
    return out


def cert79():
    """The 79-runner certificate as (speed, j) with shift j/K exactly (K must contain 324)."""
    out = []
    for v, s in CERT79:
        x = (F(s) % 1) * K
        if x.denominator != 1:
            raise ValueError("shift %s of speed %d is not on the grid" % (s, v))
        out.append((v, int(x)))
    return out


# ---------------------------------------------------------------- exact check (standard library)

def exact_gap_fr(runners, R):
    """None if the open arcs {t : ||v t + s|| < R} (s a Fraction) cover the circle, else an
    uncovered time (exact; same sweep as verify_cover.py)."""
    R = F(R)
    ivs = []
    for v, s in runners:
        v = int(v)
        s = F(s) % 1
        for k in range(-1, v + 2):
            a = (k - s - R) / v
            b = (k - s + R) / v
            if b > 0 and a < 1:
                ivs.append((a, b))
    ivs.sort()
    c = F(0)
    best = None
    i = 0
    while c <= 1:
        while i < len(ivs) and ivs[i][0] < c:
            if best is None or ivs[i][1] > best:
                best = ivs[i][1]
            i += 1
        if best is None or best <= c:
            return c
        c = best
    return None


def exact_first_gap(runners, R):
    return exact_gap_fr([(v, F(int(j) % K, K)) for v, j in runners], R)


# ---------------------------------------------------------------- float machinery (numpy)

def arcs(v, j, r):
    s = (int(j) % K) / K
    k = np.arange(-1, int(v) + 2, dtype=np.float64)
    c = (k - s) / v
    h = r / v
    return c - h, c + h


def gaps_of(Ls, Rs):
    """Uncovered components in [0, 1): start points a and lengths g (a touching point, or an
    overlap below TOL, counts as a gap of length 0, to stay on the safe side)."""
    order = np.argsort(Ls, kind="stable")
    L = Ls[order]
    Rr = Rs[order]
    run = np.maximum.accumulate(Rr)
    a = run[:-1]
    b = L[1:]
    m = (b >= a - TOL) & (a >= 0.0) & (a < 1.0)
    a = a[m]
    b = b[m]
    return a, np.maximum(b - a, 0.0)


def gaps_owned(Ls, Rs, own):
    """As gaps_of, plus the runner whose arc ends where each gap starts (left) and the runner
    whose arc starts where it ends (right)."""
    order = np.argsort(Ls, kind="stable")
    L = Ls[order]
    Rr = Rs[order]
    O = own[order]
    run = np.maximum.accumulate(Rr)
    idx = np.arange(len(Rr))
    last = np.maximum.accumulate(np.where(Rr >= run, idx, 0))
    a = run[:-1]
    b = L[1:]
    m = (b >= a - TOL) & (a >= 0.0) & (a < 1.0)
    left = O[last[:-1]][m]
    right = O[1:][m]
    a = a[m]
    b = b[m]
    return a, np.maximum(b - a, 0.0), left, right


def float_gaps(runners, r):
    Ls, Rs = [], []
    for v, j in runners:
        l, h = arcs(v, j, r)
        Ls.append(l)
        Rs.append(h)
    a, g = gaps_of(np.concatenate(Ls), np.concatenate(Rs))
    return len(a), float(g.sum())


def score(u, a, g, r, lam):
    """For speed u and every grid shift j: (number of gap components that one arc of u covers
    entirely, that number + lam * uncovered measure covered). Same as probe_y_lib.score."""
    if len(a) == 0:
        z = np.zeros(K)
        return z, z
    ph = np.mod(-u * a, 1.0)
    span = u * g
    ok = span < 2 * r
    lo = np.floor(K * (ph[ok] - r) + 1e-9).astype(np.int64) + 1
    hi = np.ceil(K * (ph[ok] - span[ok] + r) - 1e-9).astype(np.int64) - 1
    good = hi >= lo
    lo = lo[good] + K
    hi = hi[good] + K
    d = (np.bincount(lo, minlength=3 * K + 2)[:3 * K + 2]
         - np.bincount(hi + 1, minlength=3 * K + 2)[:3 * K + 2])
    c = np.cumsum(d)[:3 * K]
    full = (c[:K] + c[K:2 * K] + c[2 * K:3 * K]).astype(np.float64)
    spc = np.minimum(span, 1.0 - 1e-9)
    st = np.floor(K * (ph - spc)).astype(np.int64)
    en = np.floor(K * ph).astype(np.int64)
    en = np.minimum(en, K - 1)
    st = np.maximum(st, en - K + 1)
    nb = en - st + 1
    w = g / nb
    dd = (np.bincount(st + K, weights=w, minlength=2 * K + 2)[:2 * K + 2]
          - np.bincount(en + K + 1, weights=w, minlength=2 * K + 2)[:2 * K + 2])
    cc = np.cumsum(dd)[:2 * K]
    dens = cc[:K] + cc[K:]
    W = int(r * K)
    ext = np.concatenate([dens[K - W:], dens, dens[:W]])
    cs = np.concatenate([[0.0], np.cumsum(ext)])
    meas = cs[2 * W + 1:2 * W + 1 + K] - cs[:K]
    return full, full + lam * meas


def pick(Ss, beta, rng, cur_j):
    m = max(float(S.max()) for S in Ss)
    if beta is None:
        if float(Ss[0][cur_j]) >= m - 1e-9:
            return 0, cur_j
        opts = []
        for ci, S in enumerate(Ss):
            for j in np.flatnonzero(S >= m - 1e-9)[:64]:
                opts.append((ci, int(j)))
        return rng.choice(opts)
    ws = [np.exp(beta * (S - m)) for S in Ss]
    tots = np.array([float(w.sum()) for w in ws])
    x = rng.random() * float(tots.sum())
    ci = int(np.searchsorted(np.cumsum(tots), x, side="right"))
    ci = min(ci, len(Ss) - 1)
    cw = np.cumsum(ws[ci])
    y = rng.random() * float(cw[-1])
    j = int(np.searchsorted(cw, y, side="right"))
    return ci, min(j, K - 1)


def smooth7(x):
    for p in (2, 3, 5, 7):
        while x % p == 0:
            x //= p
    return x == 1


def speed_pool(n):
    return sorted(set(range(1, 2 * (n + 2) + 1)) | {u for u in range(1, 4 * (n + 1) + 1) if smooth7(u)})


class State(object):
    def __init__(self, runners, r):
        self.r = r
        self.rs = [[int(v), int(j)] for v, j in runners]
        self.L = []
        self.R = []
        for v, j in self.rs:
            l, h = arcs(v, j, r)
            self.L.append(l)
            self.R.append(h)

    def set(self, i, v, j):
        self.rs[i] = [int(v), int(j)]
        self.L[i], self.R[i] = arcs(v, j, self.r)

    def full(self):
        own = np.concatenate([np.full(len(x), q, dtype=np.int64) for q, x in enumerate(self.L)])
        return gaps_owned(np.concatenate(self.L), np.concatenate(self.R), own)

    def without(self, i):
        return gaps_of(np.concatenate(self.L[:i] + self.L[i + 1:]),
                       np.concatenate(self.R[:i] + self.R[i + 1:]))

    def snap(self):
        return [tuple(x) for x in self.rs]


def anneal2(start, r, R_exact, budget, seed, lam, beta0=14.0, beta1=140.0, greedy_frac=0.25,
            p_speed=0.2, Q=6, pool=None, p_target=0.7, max_exact=60, stall=None):
    rng = random.Random(seed)
    st = State(start, r)
    n = len(st.rs)
    if stall is None:
        stall = max(8.0, budget / 6.0)
    A, G, _, _ = st.full()
    start_cost = (len(A), float(G.sum()))
    best = (len(A) + lam * float(G.sum()), len(A), float(G.sum()), st.snap())
    t0 = time.time()
    last_imp = t0
    moves = kicks = exact_calls = exact_fail = 0
    found = None
    found_less = None
    while True:
        now = time.time()
        el = now - t0
        if el > budget:
            break
        A, G, LO, RO = st.full()
        c = len(A) + lam * float(G.sum())
        if c < best[0] - 1e-12:
            best = (c, len(A), float(G.sum()), st.snap())
            last_imp = now
        if len(A) == 0 and exact_calls < max_exact:
            exact_calls += 1
            if exact_first_gap(st.rs, R_exact) is None:
                found = st.snap()
                break
            exact_fail += 1
        frac = el / budget
        if frac > 1 - greedy_frac:
            beta = None
        else:
            beta = beta0 * (beta1 / beta0) ** (frac / (1 - greedy_frac))
        if beta is not None and now - last_imp > stall:
            for q, (v, j) in enumerate(best[3]):
                if st.rs[q][0] != v or st.rs[q][1] != j:
                    st.set(q, v, j)
            for q in rng.sample(range(n), 2):
                st.set(q, st.rs[q][0], rng.randrange(K))
            kicks += 1
            last_imp = now
            continue
        if len(A) > 0 and rng.random() < p_target:
            q = rng.randrange(len(A))
            i = int(LO[q]) if rng.random() < 0.5 else int(RO[q])
        else:
            i = rng.randrange(n)
        a, g = st.without(i)
        moves += 1
        if len(a) == 0 and found_less is None and exact_calls < max_exact:
            exact_calls += 1
            others = [tuple(x) for q2, x in enumerate(st.rs) if q2 != i]
            if exact_first_gap(others, R_exact) is None:
                found_less = others
        cands = [st.rs[i][0]]
        if pool and rng.random() < p_speed:
            used = set(x[0] for x in st.rs)
            free = [u for u in pool if u not in used]
            cands += rng.sample(free, min(Q, len(free)))
        Ss = [score(u, a, g, r, lam)[1] for u in cands]
        ci, j = pick(Ss, beta, rng, st.rs[i][1])
        st.set(i, cands[ci], j)
    return {"best": best, "found": found, "found_less": found_less, "moves": moves, "kicks": kicks,
            "sec": time.time() - t0, "exact_calls": exact_calls, "exact_fail": exact_fail,
            "start": start_cost}


def fmt_runners(rs):
    return " ".join("%d:%d" % (v, j) for v, j in sorted(rs))


def deletion_ranks(cert, r, lam):
    ranks = []
    for q in range(len(cert)):
        rest = cert[:q] + cert[q + 1:]
        nc, ms = float_gaps(rest, r)
        ranks.append((nc + lam * ms, nc, ms, cert[q][0], q))
    ranks.sort()
    return ranks


def pair_insert(cert, ranks, r, lam, pool, top=6):
    """Delete two of the `top` best single deletions and insert the one (speed, shift) from the
    pool that covers most of what they leave. Returns (est_cost, start runners, description)."""
    best = None
    idxs = [x[4] for x in ranks[:top]]
    for p in range(len(idxs)):
        for q in range(p + 1, len(idxs)):
            rest = [cert[k] for k in range(len(cert)) if k not in (idxs[p], idxs[q])]
            Ls = np.concatenate([arcs(v, j, r)[0] for v, j in rest])
            Rs = np.concatenate([arcs(v, j, r)[1] for v, j in rest])
            a, g = gaps_of(Ls, Rs)
            base = len(a) + lam * float(g.sum())
            used = set(v for v, _ in rest)
            for u in pool:
                if u in used:
                    continue
                full, S = score(u, a, g, r, lam)
                j = int(np.argmax(S))
                est = base - float(S[j])
                if best is None or est < best[0]:
                    desc = "del=%d,%d ins=%d:%d" % (cert[idxs[p]][0], cert[idxs[q]][0], u, j)
                    best = (est, rest + [(u, j)], desc)
    return best


def run_restarts(out, tag, starts, r, R_exact, lam, pool, total, seed, n):
    """starts: list of (name, runners, weight). Appends report lines; returns (found, overall)."""
    wsum = float(sum(w for _, _, w in starts))
    overall = None
    for k, (name, rs, w) in enumerate(starts):
        per = max(15.0, total * w / wsum)
        res = anneal2(rs, r, R_exact, per, seed + 100 + k, lam, pool=pool)
        b = res["best"]
        out.append("%s%d %s start=%d/%.3g best=%d/%.3g moves=%d kicks=%d sec=%.0f exact=%d/%d found=%s less=%s"
                   % (tag, k, name, res["start"][0], res["start"][1], b[1], b[2], res["moves"],
                      res["kicks"], res["sec"], res["exact_calls"], res["exact_fail"],
                      res["found"] is not None, res["found_less"] is not None))
        if res["found"] is not None:
            out.append("FOUND%d R=1/%d K=%d %s" % (n, n + 1, K, fmt_runners(res["found"])))
            return True, res
        if res["found_less"] is not None:
            out.append("FOUND%d R=1/%d K=%d %s" % (n - 1, n + 1, K, fmt_runners(res["found_less"])))
        if overall is None or b[0] < overall["best"][0]:
            overall = res
    return False, overall


# ---------------------------------------------------------------- probe Y2 (n = 78)

def probe_y2(label, budget=450, seed=23):
    out = ["REPORT %s K=25920" % label]
    t0 = time.time()
    try:
        if np is None:
            out.append("numpy missing")
            return "\n".join(out)
        set_K(25920)
        c79 = cert79()
        nc, ms = float_gaps(c79, 1.0 / 80)
        out.append("SELF cert79 r=1/80 comps=%d meas=%.3g" % (nc, ms))
        b78 = parse_runners(BEST78_Y1)
        nc, ms = float_gaps(b78, 1.0 / 79)
        out.append("SELF best78_y1 n=%d speeds=%d comps=%d meas=%.3g"
                   % (len(b78), len(set(v for v, _ in b78)), nc, ms))
        # sanity: the same 3 randomised runners as probe Y1, calibrated annealer
        rng = random.Random(19)
        st = [list(x) for x in c79]
        moved = rng.sample(range(len(st)), 3)
        for q in moved:
            st[q][1] = rng.randrange(K)
        res = anneal2(st, 1.0 / 80, F(1, 80), 45.0, 19, 50.0 * 80, pool=None)
        out.append("SANITY moved=%s start=%d/%.3g found=%s less=%s best=%d/%.3g moves=%d kicks=%d sec=%.0f exact=%d/%d"
                   % (",".join(str(c79[q][0]) for q in moved), res["start"][0], res["start"][1],
                      res["found"] is not None, res["found_less"] is not None, res["best"][1],
                      res["best"][2], res["moves"], res["kicks"], res["sec"], res["exact_calls"],
                      res["exact_fail"]))
        n = 78
        r = 1.0 / 79
        lam = 50.0 * (n + 1)
        ranks = deletion_ranks(c79, r, lam)
        out.append("DEL " + " ".join("%d:%d/%.2g" % (x[3], x[1], x[2]) for x in ranks[:8]))
        pool = speed_pool(n)
        pr = pair_insert(c79, ranks, r, lam, pool, top=6)
        nc, ms = float_gaps(pr[1], r)
        out.append("PAIR %s comps=%d meas=%.3g est=%.2f sec=%.0f" % (pr[2], nc, ms, pr[0], time.time() - t0))

        def drop(speed):
            return [x for x in c79 if x[0] != speed]

        starts = [("warm=BEST78_Y1", b78, 1.3), ("del=%d" % ranks[0][3], drop(ranks[0][3]), 1.0),
                  ("del=36", drop(36), 1.0), ("pair " + pr[2], pr[1], 1.0)]
        total = budget - (time.time() - t0) - 12
        hit, overall = run_restarts(out, "R", starts, r, F(1, 79), lam, pool, total, seed, n)
        if not hit and overall is not None:
            b = overall["best"]
            out.append("BEST78 comps=%d meas=%.3g K=%d %s" % (b[1], b[2], K, fmt_runners(b[3])))
        out.append("STATUS %s found78=%s elapsed=%.0f" % (label, hit, time.time() - t0))
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        out.append("ERROR " + " | ".join(tb[-6:]))
        out.append("STATUS %s error elapsed=%.0f" % (label, time.time() - t0))
    return "\n".join(out)


# ---------------------------------------------------------------- Callens's n = 63 certificate

def fetch_callens(timeout=60):
    req = urllib.request.Request(CALLENS_URL, headers={"User-Agent": "shifted-lonely-runner-probe"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    names = []
    for m in tf.getmembers():
        if m.isfile() and m.name.endswith(CALLENS_MEMBER):
            names.append(m.name)
    if not names:
        other = [m.name for m in tf.getmembers() if "cert_n063" in m.name]
        raise ValueError("member not found; similar: %s" % other[:4])
    names.sort(key=len)
    raw = tf.extractfile(tf.getmember(names[0])).read()
    return raw, len(data), names[0]


SPEED_KEYS = ("v", "vs", "vel", "speed", "speeds", "velocity", "velocities")
SHIFT_KEYS = ("a", "as", "ai", "a_i", "s", "alpha", "alphas", "shift", "shifts", "phase", "phases",
              "offset", "offsets", "numerators")
DEN_KEYS = ("den", "denom", "denominator", "shift_denominator", "modulus", "q", "D", "M", "L")


def _is_speedkey(k):
    k = str(k).lower()
    return k in SPEED_KEYS or "veloc" in k or "speed" in k


def _is_shiftkey(k):
    k = str(k).lower()
    return k in SHIFT_KEYS or "shift" in k or "phase" in k


def _scalar(x):
    return isinstance(x, (int, float, str)) and not isinstance(x, bool)


def _walk(o, depth=0):
    yield o
    if depth > 6:
        return
    if isinstance(o, dict):
        for v in o.values():
            for z in _walk(v, depth + 1):
                yield z
    elif isinstance(o, list):
        for v in o[:400]:
            if isinstance(v, (dict, list)):
                for z in _walk(v, depth + 1):
                    yield z


def _raw_pairs(obj):
    """Candidate (speeds, raw shifts) pairs of equal-length lists found in the JSON."""
    cands = []
    for node in _walk(obj):
        if isinstance(node, dict):
            sk = [k for k, v in node.items() if _is_speedkey(k) and isinstance(v, list) and v and all(_scalar(y) for y in v)]
            hk = [k for k, v in node.items() if _is_shiftkey(k) and isinstance(v, list) and v and all(_scalar(y) for y in v)]
            for a in sk:
                for b in hk:
                    if len(node[a]) == len(node[b]):
                        cands.append((list(node[a]), list(node[b])))
            if len(node) >= 2 and all(str(k).isdigit() and _scalar(v) for k, v in node.items()):
                cands.append(([int(k) for k in node], [node[k] for k in node]))
        if isinstance(node, list) and len(node) >= 2:
            if all(isinstance(x, list) and len(x) >= 2 and _scalar(x[0]) and _scalar(x[1]) for x in node):
                cands.append(([x[0] for x in node], [x[1] for x in node]))
            if all(isinstance(x, dict) for x in node):
                ks = [k for k in node[0] if _is_speedkey(k)]
                hs = [k for k in node[0] if _is_shiftkey(k)]
                if ks and hs and all(ks[0] in x and hs[0] in x for x in node):
                    cands.append(([x[ks[0]] for x in node], [x[hs[0]] for x in node]))
    return cands


def _dens(obj):
    out = []
    for node in _walk(obj):
        if isinstance(node, dict):
            for k, v in node.items():
                if str(k) in DEN_KEYS or str(k).lower() in DEN_KEYS:
                    if isinstance(v, int) and not isinstance(v, bool) and v > 1:
                        out.append(v)
    return out


def parse_cert(obj, extra_dens=(520,)):
    """Return (runners as (speed, Fraction shift), description) for the first reading of the JSON
    whose runners cover the circle exactly at radius 1/(n+1). Raises ValueError if none does."""
    dens = []
    for d in _dens(obj) + list(extra_dens) + [1]:
        if d not in dens:
            dens.append(d)
    tried = []
    for speeds, shifts in _raw_pairs(obj):
        try:
            vs = [int(x) for x in speeds]
        except Exception:
            continue
        if len(set(vs)) != len(vs) or min(vs) <= 0:
            continue
        readings = []
        if all(isinstance(x, str) for x in shifts):
            try:
                readings.append(("str", [F(x) for x in shifts]))
            except Exception:
                pass
        elif all(isinstance(x, int) for x in shifts):
            for d in dens:
                readings.append(("int/%d" % d, [F(x, d) for x in shifts]))
        else:
            try:
                readings.append(("float", [F(str(x)).limit_denominator(100000) for x in shifts]))
            except Exception:
                pass
        for name, fr in list(readings):
            readings.append((name + "*v", [F(v) * s for v, s in zip(vs, fr)]))
        n = len(vs)
        for name, fr in readings:
            tried.append("%d:%s" % (n, name))
            rs = list(zip(vs, fr))
            if exact_gap_fr(rs, F(1, n + 1)) is None:
                return rs, "n=%d reading=%s" % (n, name)
    raise ValueError("no reading covers; tried %s" % ",".join(tried[:12]))


def grid_for(fracs, target=25000, cap=100000):
    l = 1
    for s in fracs:
        d = (F(s) % 1).denominator
        l = l * d // math.gcd(l, d)
    if l > cap:
        raise ValueError("lcm of denominators %d too large" % l)
    return l * max(1, target // l)


# ---------------------------------------------------------------- probe Y3 (n = 62 from Callens)

def probe_y3(label, budget=450, seed=31):
    out = ["REPORT %s" % label]
    t0 = time.time()
    ok63 = False
    try:
        if np is None:
            out.append("numpy missing")
            return "\n".join(out)
        try:
            raw, nbytes, member = fetch_callens()
            sha = hashlib.sha256(raw).hexdigest()
            out.append("NET ok tar=%d member=%s bytes=%d sha_ok=%s" % (nbytes, member[-60:], len(raw), sha == CALLENS_SHA256))
            head = raw[:260].decode("utf-8", "replace")
            out.append("HEAD " + "".join(ch if 32 <= ord(ch) < 127 else " " for ch in head))
            obj = json.loads(raw.decode("utf-8"))
            rs, desc = parse_cert(obj)
            Kc = grid_for([s for _, s in rs])
            set_K(Kc)
            c63 = [(v, int((F(s) % 1) * Kc)) for v, s in rs]
            n0 = len(c63)
            ex = exact_first_gap(c63, F(1, n0 + 1)) is None
            nc, ms = float_gaps(c63, 1.0 / (n0 + 1))
            out.append("CERT %s maxv=%d K=%d exact_cover=%s float_comps=%d sec=%.0f"
                       % (desc, max(v for v, _ in c63), Kc, ex, nc, time.time() - t0))
            ok63 = ex and nc == 0
        except Exception as e:
            out.append("ERROR63 %s: %s" % (type(e).__name__, str(e)[:200]))
        if ok63:
            n = n0 - 1
            r = 1.0 / (n + 1)
            lam = 50.0 * (n + 1)
            ranks = deletion_ranks(c63, r, lam)
            out.append("DEL " + " ".join("%d:%d/%.2g" % (x[3], x[1], x[2]) for x in ranks[:8]))
            pool = speed_pool(n)
            starts = [("del=%d" % x[3], [y for y in c63 if y[0] != x[3]], 1.0) for x in ranks[:4]]
            total = budget - (time.time() - t0) - 12
            hit, overall = run_restarts(out, "C", starts, r, F(1, n + 1), lam, pool, total, seed, n)
            if not hit and overall is not None:
                b = overall["best"]
                out.append("BEST%d comps=%d meas=%.3g K=%d %s" % (n, b[1], b[2], K, fmt_runners(b[3])))
            out.append("STATUS %s found%d=%s elapsed=%.0f" % (label, n, hit, time.time() - t0))
        else:
            # fallback: more n = 78 restarts so the probe time is not wasted
            set_K(25920)
            c79 = cert79()
            n = 78
            r = 1.0 / 79
            lam = 50.0 * (n + 1)
            pool = speed_pool(n)
            starts = [("del=3", [x for x in c79 if x[0] != 3], 1.0),
                      ("del=45", [x for x in c79 if x[0] != 45], 1.0),
                      ("warm=BEST78_Y1", parse_runners(BEST78_Y1), 1.0)]
            total = budget - (time.time() - t0) - 12
            hit, overall = run_restarts(out, "F", starts, r, F(1, 79), lam, pool, total, seed, n)
            if not hit and overall is not None:
                b = overall["best"]
                out.append("BEST78 comps=%d meas=%.3g K=%d %s" % (b[1], b[2], K, fmt_runners(b[3])))
            out.append("STATUS %s fallback78 found78=%s elapsed=%.0f" % (label, hit, time.time() - t0))
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        out.append("ERROR " + " | ".join(tb[-6:]))
        out.append("STATUS %s error elapsed=%.0f" % (label, time.time() - t0))
    return "\n".join(out)
