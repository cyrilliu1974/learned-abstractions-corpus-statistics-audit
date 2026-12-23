"""Phase-3: causal diagnosis of symbol emergence.

No search teacher, no hand-set instruction budget K. A population of linear
proposer policies co-evolves with a shared token dictionary. The dictionary
is mined only from the population's own successful trajectories
(wake-sleep abstraction) and admitted only when its expected saving under
the joint objective exceeds its maintenance cost:

    objective cost = expanded_steps + lam * instructions + dict_cost

lam is the price of one instruction (communication), swept to locate the
phase transition where symbols go from useless (usage 0.0) to necessary
(removal collapses performance). Executor is deterministic and sees only
instruction IDs.

Three minimal substrate environments share the same co-evolution loop:
  - AddChainEnv : primitive = add two existing elements (offset pair)
  - SortEnv     : primitive = comparator (i,j) on an array (sorting network)
  - GridEnv     : primitive = move (dx,dy) on a walled grid (navigation)
Tokens are sequences of primitives in each environment.
"""
import math, random
from collections import Counter
import numpy as np

DICT_COST_PER_PRIM = 0.005   # amortized dictionary maintenance, per episode

# ---------------------------------------------------------------- envs
class AddChainEnv:
    name = "addchain"; dim = 10
    def tasks(self, rng, k, lo=33, hi=255):
        return [rng.randint(lo, hi) for _ in range(k)]
    def reset(self, n): return (1,)
    def done(self, state, n): return state[-1] == n
    def progress(self, state, n): return math.log2(state[-1]) / math.log2(n)
    def candidates(self, state, n, tokens):
        chain = list(state); last = chain[-1]; out = []; seen = set()
        for idx, x in enumerate(chain):
            s = last + x
            if last < s <= n and s not in seen:
                seen.add(s)
                out.append((('P', (1, len(chain)-idx)), ((1, len(chain)-idx),),
                            tuple(chain+[s]),
                            self._feat(chain, n, s, 0, 1, len(chain)-idx)))
        for tid, tok in enumerate(tokens):
            tmp = list(chain); ok = True
            for a, b in tok:
                if a > len(tmp) or b > len(tmp): ok = False; break
                s = tmp[-a] + tmp[-b]
                if s <= tmp[-1] or s > n: ok = False; break
                tmp.append(s)
            if ok:
                out.append((('T', tid), tuple(tok), tuple(tmp),
                            self._feat(chain, n, tmp[-1], 1, len(tok), 1)))
        return out
    def _feat(self, chain, n, s, is_tok, tok_len, offset):
        last = chain[-1]
        h = math.ceil(math.log2(n/s)) if s < n else 0
        return np.array([
            math.log2(s/last)/2, s/n, 1.0 if s == n else 0.0,
            float(is_tok), tok_len/4, 1.0/max(1, offset),
            1.0 if n % s == 0 else 0.0,
            1.0 if (n-s) in chain else 0.0,
            h/8, len(chain)/16], dtype=np.float64)
    def human_dict(self):
        return [((1,1),(1,1)), ((1,1),(1,1),(1,1)),
                ((1,1),(1,2)), ((1,1),(1,1),(1,2))]
    def shuffled(self, tokens, rng):
        pool = [p for t in tokens for p in t]
        if not pool: return []
        return [tuple(rng.choice(pool) for _ in t) for t in tokens]

class SortEnv:
    """Adaptive sorting: executor holds array, comparator swaps if inverted.
    Expanded step = one comparator executed (swap or not, inside tokens)."""
    name = "sort"; dim = 9
    def __init__(self, size=6): self.size = size
    def tasks(self, rng, k):
        out = []
        for _ in range(k):
            p = list(range(self.size)); rng.shuffle(p); out.append(tuple(p))
        return out
    def reset(self, task): return task
    def done(self, state, task): return list(state) == sorted(state)
    def _inv(self, a):
        return sum(1 for i in range(len(a)) for j in range(i+1, len(a)) if a[i] > a[j])
    def progress(self, state, task):
        m = self.size*(self.size-1)/2
        return 1 - self._inv(state)/m
    def _apply(self, state, comp):
        a = list(state); i, j = comp
        if a[i] > a[j]: a[i], a[j] = a[j], a[i]
        return tuple(a)
    def candidates(self, state, task, tokens):
        out = []; inv0 = self._inv(state)
        for i in range(self.size):
            for j in range(i+1, self.size):
                if state[i] > state[j]:
                    ns = self._apply(state, (i, j))
                    out.append((('P', (i, j)), ((i, j),), ns,
                                self._feat(state, ns, inv0, i, j, 0, 1)))
        for tid, tok in enumerate(tokens):
            ns = state
            for comp in tok: ns = self._apply(ns, comp)
            if ns != state:
                out.append((('T', tid), tuple(tok), ns,
                            self._feat(state, ns, inv0, tok[0][0], tok[0][1], 1, len(tok))))
        return out
    def _feat(self, state, ns, inv0, i, j, is_tok, tok_len):
        red = (inv0 - self._inv(ns)) / max(1, inv0)
        return np.array([red, 1.0 if list(ns) == sorted(ns) else 0.0,
                         float(is_tok), tok_len/4, (j-i)/self.size,
                         1.0 if j == i+1 else 0.0, i/self.size, j/self.size,
                         inv0/15], dtype=np.float64)
    def human_dict(self):
        s = self.size
        return [tuple((i, i+1) for i in range(s-1)),
                tuple((i, i+1) for i in range(s-2, -1, -1)),
                ((0, s-1), (0, s//2), (s//2, s-1))]
    def shuffled(self, tokens, rng):
        pool = [p for t in tokens for p in t]
        if not pool: return []
        return [tuple(rng.choice(pool) for _ in t) for t in tokens]

class GridEnv:
    """Navigation: primitive = unit move; walls block. Token = move macro."""
    name = "grid"; dim = 9
    MOVES = ((1,0), (-1,0), (0,1), (0,-1))
    def __init__(self, size=6, wall_p=0.15): self.size = size; self.wall_p = wall_p
    def tasks(self, rng, k):
        out = []
        while len(out) < k:
            walls = frozenset((x, y) for x in range(self.size) for y in range(self.size)
                              if rng.random() < self.wall_p
                              and (x, y) not in ((0,0), (self.size-1, self.size-1)))
            if self._reachable(walls): out.append(walls)
        return out
    def _reachable(self, walls):  # task validity only; never a teacher
        seen = {(0,0)}; frontier = [(0,0)]
        while frontier:
            x, y = frontier.pop()
            if (x, y) == (self.size-1, self.size-1): return True
            for dx, dy in self.MOVES:
                q = (x+dx, y+dy)
                if 0 <= q[0] < self.size and 0 <= q[1] < self.size \
                        and q not in walls and q not in seen:
                    seen.add(q); frontier.append(q)
        return False
    def reset(self, task): return (0, 0)
    def done(self, state, task): return state == (self.size-1, self.size-1)
    def _dist(self, state):
        return abs(state[0]-(self.size-1)) + abs(state[1]-(self.size-1))
    def progress(self, state, task):
        return 1 - self._dist(state)/(2*(self.size-1))
    def _step(self, state, walls, mv):
        q = (state[0]+mv[0], state[1]+mv[1])
        if 0 <= q[0] < self.size and 0 <= q[1] < self.size and q not in walls:
            return q
        return None
    def candidates(self, state, task, tokens):
        out = []; d0 = self._dist(state)
        for mv in self.MOVES:
            ns = self._step(state, task, mv)
            if ns is not None:
                out.append((('P', mv), (mv,), ns,
                            self._feat(state, ns, d0, mv, 0, 1)))
        for tid, tok in enumerate(tokens):
            ns = state; ok = True
            for mv in tok:
                ns2 = self._step(ns, task, mv)
                if ns2 is None: ok = False; break
                ns = ns2
            if ok and ns != state:
                out.append((('T', tid), tuple(tok), ns,
                            self._feat(state, ns, d0, tok[0], 1, len(tok))))
        return out
    def _feat(self, state, ns, d0, mv, is_tok, tok_len):
        return np.array([(d0-self._dist(ns))/2, 1.0 if self._dist(ns) == 0 else 0.0,
                         float(is_tok), tok_len/4,
                         1.0 if mv == (1,0) else 0.0, 1.0 if mv == (0,1) else 0.0,
                         state[0]/self.size, state[1]/self.size,
                         d0/10], dtype=np.float64)
    def human_dict(self):
        return [((1,0),(1,0)), ((0,1),(0,1)), ((1,0),(0,1)), ((0,1),(1,0)),
                ((1,0),(1,0),(0,1),(0,1))]
    def shuffled(self, tokens, rng):
        return [tuple(rng.choice(self.MOVES) for _ in t) for t in tokens]

ENVS = {"addchain": AddChainEnv, "sort": SortEnv, "grid": GridEnv}

# ---------------------------------------------------------------- rollout
def rollout(env, w, task, tokens, max_ins=40, rng=None, temp=0.0):
    """Greedy (or sampled) proposer -> deterministic executor.
    Returns dict with success, expanded steps, instructions, token uses,
    primitive sequence, instruction sequence."""
    state = env.reset(task); steps = 0; ins = 0; tok_use = 0
    prims = []; instructions = []
    while not env.done(state, task) and ins < max_ins:
        cands = env.candidates(state, task, tokens)
        if not cands: break
        X = np.array([c[3] for c in cands])
        scores = X @ w
        if temp > 0 and rng is not None:
            p = np.exp((scores-scores.max())/temp); p /= p.sum()
            pick = int(rng.choice(len(cands), p=p))
        else:
            pick = int(np.argmax(scores))
        instr, prim_seq, state, _ = cands[pick]
        instructions.append(instr); prims.extend(prim_seq)
        steps += len(prim_seq); ins += 1
        tok_use += 1 if instr[0] == 'T' else 0
    return dict(success=env.done(state, task), steps=steps, instructions=ins,
                token_uses=tok_use, prims=prims, instruction_seq=instructions,
                progress=env.progress(state, task))

def episode_cost(r, lam, tokens):
    dict_cost = DICT_COST_PER_PRIM * sum(len(t) for t in tokens)
    if r["success"]:
        return r["steps"] + lam*r["instructions"] + dict_cost
    return 30 + 10*(1-r["progress"]) + 0.1*r["steps"] + lam*r["instructions"] + dict_cost

def evaluate(env, w, tasks, tokens, lam):
    rs = [rollout(env, w, t, tokens) for t in tasks]
    return dict(
        success=round(float(np.mean([r["success"] for r in rs])), 4),
        mean_steps=round(float(np.mean([r["steps"] for r in rs])), 3),
        mean_instructions=round(float(np.mean([r["instructions"] for r in rs])), 3),
        token_use_rate=round(float(np.sum([r["token_uses"] for r in rs]) /
                                   max(1, np.sum([r["instructions"] for r in rs]))), 4),
        mean_cost=round(float(np.mean([episode_cost(r, lam, tokens) for r in rs])), 4),
        rollouts=rs)

# ---------------------------------------------------------------- mining
def mine_dictionary(trajectories, lam, max_tokens=6, max_len=4):
    """Admit recurring primitive substrings from own successful trajectories
    iff expected instruction saving under price lam beats maintenance cost.
    At lam=0 nothing is admitted: symbols have no causal value."""
    succ = [t for t in trajectories if t]
    if not succ or lam <= 0:
        return [], []
    cnt = Counter()
    for seq in succ:
        seen = set()
        for L in range(2, max_len+1):
            for i in range(len(seq)-L+1):
                seen.add(tuple(seq[i:i+L]))
        for pat in seen: cnt[pat] += 1
    scored = []
    for pat, c in cnt.items():
        if c < 3: continue
        uses_per_ep = c/len(succ)
        gain = lam*uses_per_ep*(len(pat)-1) - DICT_COST_PER_PRIM*len(pat)
        if gain > 0: scored.append((gain, pat))
    scored.sort(reverse=True)
    tokens, gains = [], []
    for gain, pat in scored:
        if any(set(pat) <= set(t) and len(pat) <= len(t) for t in tokens):
            continue
        tokens.append(pat); gains.append(round(gain, 4))
        if len(tokens) >= max_tokens: break
    return tokens, gains

def random_admission_dictionary(env, trajectories, lam, rng, mode):
    """Random-admission null (phase 5): same admission
    schedule and same dictionary size/length template as mining would
    produce at this point, but token CONTENT is random instead of
    frequency/gain-selected. mode='marg': primitives resampled from the
    elite trajectories' primitive pool (marginal distribution preserved);
    mode='unif': primitives uniform over the environment support
    (addchain offsets 1..7, grid moves, sort comparators), destroying
    the marginal. Only the template (count/lengths) is taken from
    mining; content selection is the sole difference from 'mined'."""
    template, _ = mine_dictionary(trajectories, lam)
    if not template:
        return []
    if mode == "marg":
        pool = [p for seq in trajectories for p in seq]
        if not pool:
            return []
        return [tuple(rng.choice(pool) for _ in t) for t in template]
    if mode == "unif":
        if env.name == "addchain":
            return [tuple((1, rng.randint(1, 7)) for _ in t) for t in template]
        if env.name == "grid":
            return [tuple(rng.choice(env.MOVES) for _ in t) for t in template]
        if env.name == "sort":
            s = env.size
            return [tuple(tuple(sorted(rng.sample(range(s), 2)))
                          for _ in t) for t in template]
        raise ValueError(env.name)
    raise ValueError(mode)

# ---------------------------------------------------------------- co-evolution
def coevolve(env, lam, seed=0, pop_size=40, generations=60, batch=24,
             train_tasks=None, frozen_tokens=None, mine_every=10,
             sigma=0.35, log=None, init_w=None, admission="mined"):
    """Population of linear policies; shared dictionary mined from own
    trajectories every `mine_every` generations (unless frozen).
    No search teacher anywhere: trajectories come from current policies.
    admission: 'mined' (frequency/gain selection, default),
    'random_marg' / 'random_unif' (random-admission co-evolution null:
    identical schedule/template, random content; phase 5)."""
    rng = random.Random(seed); nrng = np.random.default_rng(seed)
    if train_tasks is None:
        train_tasks = env.tasks(random.Random(1000+seed), 96)
    if init_w is not None:
        pop = [np.array(init_w, dtype=np.float64)] + \
              [np.array(init_w, dtype=np.float64) + nrng.normal(0, 0.2, env.dim)
               for _ in range(pop_size-1)]
    else:
        pop = [nrng.normal(0, 0.5, env.dim) for _ in range(pop_size)]
    tokens = list(frozen_tokens) if frozen_tokens is not None else []
    history = []
    best_w, best_cost = None, float("inf")
    best_pair = None  # (w, tokens_snapshot, gen) contemporary pairing (phase4 fix)
    for gen in range(generations):
        batch_tasks = rng.sample(train_tasks, min(batch, len(train_tasks)))
        scored = []
        for w in pop:
            ev = evaluate(env, w, batch_tasks, tokens, lam)
            scored.append((ev["mean_cost"], w, ev))
        scored.sort(key=lambda x: x[0])
        elite = scored[:max(4, pop_size//5)]
        if elite[0][0] < best_cost:
            best_cost, best_w = elite[0][0], elite[0][1].copy()
            best_pair = (elite[0][1].copy(), list(tokens), gen)
        history.append(dict(gen=gen, best_cost=round(elite[0][0], 3),
                            success=elite[0][2]["success"],
                            token_use_rate=elite[0][2]["token_use_rate"],
                            n_tokens=len(tokens)))
        if log: log(history[-1])
        # dictionary co-evolution from elites' own trajectories
        if frozen_tokens is None and (gen+1) % mine_every == 0 and gen+1 < generations:
            trajs = []
            for _, w, _ in elite:
                for t in batch_tasks:
                    r = rollout(env, w, t, tokens)
                    if r["success"]: trajs.append(r["prims"])
            if admission == "mined":
                new_tokens, gains = mine_dictionary(trajs, lam)
            elif admission in ("random_marg", "random_unif"):
                # separate RNG stream: main evolution schedule (batch
                # sampling, mutation) stays identical across conditions
                adm_rng = random.Random(7919 * seed + gen)
                new_tokens = random_admission_dictionary(
                    env, trajs, lam, adm_rng, admission.split("_", 1)[1])
            else:
                raise ValueError(admission)
            if new_tokens: tokens = new_tokens
        # next generation
        new_pop = [w.copy() for _, w, _ in elite[:4]]
        s = sigma*(1 - 0.6*gen/max(1, generations-1))
        while len(new_pop) < pop_size:
            parent = rng.choice(elite)[1]
            child = parent + nrng.normal(0, s, env.dim)
            new_pop.append(child)
        pop = new_pop
    # final elite re-evaluation on full train set
    final = evaluate(env, best_w, train_tasks, tokens, lam)
    return dict(w=best_w, tokens=tokens, history=history,
                # phase4 pairing fix: contemporary (policy, dictionary) pair;
                # legacy w/tokens above may mix early policy + late dictionary
                w_paired=best_pair[0], tokens_paired=best_pair[1],
                pair_gen=best_pair[2],
                train_eval={k: v for k, v in final.items() if k != "rollouts"},
                lam=lam, seed=seed)

# ---------------------------------------------------------------- channel interception (DRCB diagnosis)
def apply_prims(env, state, prims, task):
    """Executor applies a primitive sequence; None if invalid."""
    if env.name == "addchain":
        chain = list(state)
        for a, b in prims:
            if a > len(chain) or b > len(chain): return None
            s = chain[-a] + chain[-b]
            if s <= chain[-1]: return None
            chain.append(s)
        return tuple(chain)
    if env.name == "sort":
        ns = state
        for comp in prims: ns = env._apply(ns, comp)
        return ns
    if env.name == "grid":
        ns = state
        for mv in prims:
            ns = env._step(ns, task, mv)
            if ns is None: return None
        return ns
    raise ValueError(env.name)

def channel_rollout(env, w, task, tokens, channel_perm=None, max_ins=40):
    """Proposer emits instruction IDs; channel may permute token IDs in
    transit (DRCB channel interception). Proposer scores candidates by the
    intended token; executor executes the permuted token. Token candidates
    canonically ordered by primitive sequence so dictionary relabelling
    (same permutation both sides) is an exact-zero control."""
    state = env.reset(task); steps = 0; ins = 0; tok_use = 0; prims = []
    while not env.done(state, task) and ins < max_ins:
        cands = env.candidates(state, task, tokens)
        if not cands: break
        prim_c = [c for c in cands if c[0][0] == 'P']
        tok_c = sorted([c for c in cands if c[0][0] == 'T'], key=lambda c: c[1])
        cands = prim_c + tok_c
        scores = np.array([c[3] for c in cands]) @ w
        instr, prim_seq, new_state, _ = cands[int(np.argmax(scores))]
        if instr[0] == 'T' and channel_perm is not None:
            exec_prims = tokens[channel_perm[instr[1]]]
            ns = apply_prims(env, state, exec_prims, task)
            if ns is None:
                ins += 1; tok_use += 1; steps += len(exec_prims)
                prims.extend(exec_prims)
                break
            state = ns; prim_seq = exec_prims
        else:
            state = new_state
        prims.extend(prim_seq); steps += len(prim_seq); ins += 1
        tok_use += 1 if instr[0] == 'T' else 0
    return dict(success=env.done(state, task), steps=steps, instructions=ins,
                token_uses=tok_use, prims=prims,
                progress=env.progress(state, task))

def channel_evaluate(env, w, tasks, tokens, lam, channel_perm=None):
    rs = [channel_rollout(env, w, t, tokens, channel_perm) for t in tasks]
    return dict(
        success=round(float(np.mean([r["success"] for r in rs])), 4),
        mean_steps=round(float(np.mean([r["steps"] for r in rs])), 3),
        mean_instructions=round(float(np.mean([r["instructions"] for r in rs])), 3),
        token_use_rate=round(float(np.sum([r["token_uses"] for r in rs]) /
                                   max(1, np.sum([r["instructions"] for r in rs]))), 4),
        mean_cost=round(float(np.mean([episode_cost(r, lam, tokens) for r in rs])), 4),
        costs=[episode_cost(r, lam, tokens) for r in rs],
        successes=[float(r["success"]) for r in rs])

# ---------------------------------------------------------------- individual-genome co-evolution (v2)
def coevolve_individual(env, lam, seed=0, pop_size=40, generations=60, batch=24,
                        train_tasks=None, sigma=0.35):
    """Dictionary is part of each individual's genome. Token admission is
    NOT computed from lam: offspring inherit/mutate tokens (add a substring
    of the parent's own successful trajectory, delete, mutate a primitive),
    and selection under the joint objective decides what survives. This
    removes the by-construction element of the mining-gain criterion."""
    rng = random.Random(seed); nrng = np.random.default_rng(seed)
    if train_tasks is None:
        train_tasks = env.tasks(random.Random(1000+seed), 96)
    pop = [(nrng.normal(0, 0.5, env.dim), ()) for _ in range(pop_size)]
    history = []; best = None; best_cost = float("inf")
    for gen in range(generations):
        batch_tasks = rng.sample(train_tasks, min(batch, len(train_tasks)))
        scored = []
        for w, tokens in pop:
            ev = evaluate(env, w, batch_tasks, list(tokens), lam)
            scored.append((ev["mean_cost"], w, tokens, ev))
        scored.sort(key=lambda x: x[0])
        elite = scored[:max(4, pop_size//5)]
        if elite[0][0] < best_cost:
            best_cost = elite[0][0]; best = (elite[0][1].copy(), elite[0][2])
        history.append(dict(gen=gen, best_cost=round(elite[0][0], 3),
                            success=elite[0][3]["success"],
                            token_use_rate=elite[0][3]["token_use_rate"],
                            n_tokens=len(elite[0][2])))
        # primitive pool from elites' own trajectories (for token mutation)
        prim_pool = [p for _, _, _, ev in elite for r in ev["rollouts"]
                     for p in r["prims"]]
        new_pop = [(w.copy(), tokens) for _, w, tokens, _ in elite[:4]]
        s = sigma*(1 - 0.6*gen/max(1, generations-1))
        while len(new_pop) < pop_size:
            _, pw, ptoks, pev = rng.choice(elite)
            child_w = pw + nrng.normal(0, s, env.dim)
            toks = list(ptoks)
            u = rng.random()
            if u < 0.35 and len(toks) < 6:
                # add substring of parent's own successful trajectory
                succ = [r["prims"] for r in pev["rollouts"]
                        if r["success"] and len(r["prims"]) >= 2]
                if succ:
                    seq = rng.choice(succ)
                    L = rng.randint(2, min(4, len(seq)))
                    i = rng.randint(0, len(seq)-L)
                    pat = tuple(seq[i:i+L])
                    if pat not in toks: toks.append(pat)
            elif u < 0.5 and toks:
                toks.pop(rng.randrange(len(toks)))
            elif u < 0.65 and toks and prim_pool:
                ti = rng.randrange(len(toks))
                tok = list(toks[ti])
                tok[rng.randrange(len(tok))] = rng.choice(prim_pool)
                toks[ti] = tuple(tok)
            new_pop.append((child_w, tuple(toks)))
        pop = new_pop
    w, tokens = best
    final = evaluate(env, w, train_tasks, list(tokens), lam)
    return dict(w=w, tokens=list(tokens), history=history,
                train_eval={k: v for k, v in final.items() if k != "rollouts"},
                lam=lam, seed=seed)
