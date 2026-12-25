"""Compile musical rules into repeatable, constraint-aware performances."""
from array import array
from math import exp, log, log2, sqrt
from operator import index
from random import Random



def _reverse(graph):
    incoming = [{} for _ in graph]
    for i, row in enumerate(graph):
        for j, count in row.items():
            incoming[j][i] = count
    return incoming


def _cycles(graph):
    """Iterative Kosaraju: discard lead-ins, dead ends and one-way exits."""
    order, seen = [], set()
    for root in range(len(graph)):
        if root in seen:
            continue
        seen.add(root)
        stack = [(root, iter(graph[root]))]
        while stack:
            i, edges = stack[-1]
            j = next(edges, None)
            if j is None:
                order.append(i)
                stack.pop()
            elif j not in seen:
                seen.add(j)
                stack.append((j, iter(graph[j])))
    reverse = _reverse(graph)
    for root in reversed(order):
        if root not in seen:
            continue
        seen.remove(root)
        group = [root]
        for i in group:
            for j in reverse[i]:
                if j in seen:
                    seen.remove(j)
                    group.append(j)
        if len(group) > 1 or root in graph[root]:
            yield sorted(group)


def _perron(graph):
    """Positive eigenvector of a strongly connected adjacency matrix."""
    h = [1.] * len(graph)
    rows = [tuple(row.items()) for row in graph]
    for _ in range(10000):
        y = [h[r[0][0]]*r[0][1] if len(r) == 1 else sum(h[j]*w for j, w in r)
             for r in rows]
        ratios = [a/b for a, b in zip(y, h)]
        lo, hi = min(ratios), max(ratios)
        if hi-lo <= 1e-11*lo:
            return h, (lo+hi)/2
        # Damping also works for periodic components.
        h = [sqrt(a*b) for a, b in zip(y, h)]
        scale = max(h)
        h = [a/scale for a in h]
    raise ArithmeticError("Perron iteration did not converge")


def compose(rule, initial, *args, max_states=50000):
    """Compile a music rule into a model for continuous performances.

    ``initial`` seeds exploration; playback starts from the model's balanced
    starting distribution. Only the most varied recurrent passage is kept.
    Events can represent pitches, chord choices, or other musical decisions.
    """
    keys = [(initial, None)]
    ids = {keys[0]: 0}
    graph = []
    for state, _ in keys:
        row = {}
        for key, count in rule(state, *args).items():
            if key not in ids:
                if len(keys) >= max_states:
                    raise ValueError("Music rule exceeded max_states")
                ids[key] = len(keys)
                keys.append(key)
            row[ids[key]] = count
        graph.append(row)
    best = None
    for group in _cycles(graph):
        local = {i: k for k, i in enumerate(group)}
        rows = [{local[j]: w for j, w in graph[i].items() if j in local} for i in group]
        right, rho = _perron(rows)
        if best is None or rho > best[0]:
            best = rho, group, rows, right
    if best is None:
        raise ValueError("No reachable cycle permits infinite music")
    rho, group, rows, right = best
    return MusicModel([keys[i] for i in group], rows, right, rho)


class MusicModel:
    def __init__(self, keys, rows, right, rho):
        self.states, self.events = zip(*keys)
        self.state_count = len(rows)
        self.transition_count = sum(map(len, rows))
        self._growth_rate = rho
        left, _ = _perron(_reverse(rows))
        mass = [a*b for a, b in zip(left, right)]
        total = sum(mass)
        self.starting_weights = [x/total for x in mass]
        self.transitions = []
        for row in rows:
            # Count continuations, not just the number of legal next notes.
            norm = sum(w*right[j] for j, w in row.items())
            self.transitions.append(tuple((j, w*right[j]/norm) for j, w in row.items()))

    def variety_bits_per_event(self):
        """Measure the model's average choice variety in bits per event."""
        return -sum(mass*p*log2(p) for mass, row in zip(self.starting_weights, self.transitions) for _, p in row)

    def perform(self, seed=None):
        """Start a reproducible stream of events."""
        return Performance(self, seed)

    def export_c(self, name="canon"):
        from .export_c import export_header
        return export_header(self, name)


class Performance:
    def __init__(self, model, seed):
        self.model = model
        self._random = Random(seed)
        self._state_index = None
        self._future_weights = {}
        self._requirements = {}
        self.tick = 0
        self.log_constraint_likelihood = 0.

    @property
    def state(self):
        return None if self._state_index is None else self.model.states[self._state_index]

    @property
    def constraint_likelihood(self):
        """Likelihood of the future requirements when last installed."""
        return exp(self.log_constraint_likelihood)

    @property
    def has_pending_requirements(self):
        return bool(self._requirements)

    def require(self, after, predicate):
        """Require a future musical state; ``after=1`` is the next event."""
        return self.require_all(((after, predicate),))

    def require_all(self, requirements):
        """Require several future states; offsets are relative to now.

        Requirements are installed together, or left unchanged if impossible.
        """
        targets = self._requirements.copy()
        for after, predicate in requirements:
            when = self.tick+index(after)
            if when <= self.tick:
                raise ValueError("after must be positive")
            targets[when] = targets.get(when, ())+(predicate,)
        future = {}
        h = [1.]*self.model.state_count
        mass = 0.
        for t in range(max(targets, default=self.tick), self.tick, -1):
            for predicate in targets.get(t, ()):
                h = [v if predicate(s) else 0. for s, v in zip(self.model.states, h)]
                peak = max(h)
                if not peak:
                    raise ValueError("Impossible future requirement")
                h = [v/peak for v in h]
                mass += log(peak)
            future[t] = array('d', h)
            if t > self.tick+1 or self._state_index is not None:
                h = [h[r[0][0]] if len(r) == 1 else sum(p*h[j] for j, p in r)
                     for r in self.model.transitions]
        prob = (sum(p*v for p, v in zip(self.model.starting_weights, h)) if self._state_index is None
                else h[self._state_index])
        if not prob:
            raise ValueError("Unreachable from the current state")
        self.log_constraint_likelihood = mass+log(prob)
        self._requirements, self._future_weights = targets, future
        return self

    def __iter__(self):
        return self

    def __next__(self):
        self.tick += 1
        self._requirements.pop(self.tick, None)
        h = self._future_weights.pop(self.tick, None)
        if self._state_index is None:
            choices = range(self.model.state_count)
            weights = self.model.starting_weights
        else:
            row = self.model.transitions[self._state_index]
            if len(row) == 1:
                self._state_index = row[0][0]
                return self.model.events[self._state_index]
            choices, weights = zip(*row)
        if h is not None:
            weights = [p*h[j] for j, p in zip(choices, weights)]
        self._state_index = self._random.choices(choices, weights)[0]
        return self.model.events[self._state_index]
