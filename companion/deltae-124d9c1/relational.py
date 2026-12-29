"""Exact finite extensional relations and declared dependency contracts.

Integer codes denote values in explicit finite catalogues, not shared scores.
Join/enumeration agreement does not authenticate a scientific source or premise.
Dependency acyclicity does not prove implications or forbid runtime feedback.
"""
from dataclasses import dataclass
from itertools import combinations, product


@dataclass(frozen=True)
class Relation:
    name: str
    scope: tuple
    rows: tuple


def validate(domains, relations):
    if not domains or any(not isinstance(k, str) or not k for k in domains):
        raise ValueError('nonempty named carrier required')
    for values in domains.values():
        if not values or len(set(values)) != len(values) or any(type(x) is not int for x in values):
            raise ValueError('distinct integer values required')
    names = set()
    for relation in relations:
        if not relation.name or relation.name in names:
            raise ValueError('duplicate or empty relation name')
        names.add(relation.name)
        if len(set(relation.scope)) != len(relation.scope) or not set(relation.scope) <= set(domains):
            raise ValueError('invalid relation scope')
        if len(set(relation.rows)) != len(relation.rows):
            raise ValueError('duplicate relation row')
        for row in relation.rows:
            if len(row) != len(relation.scope) or any(type(x) is not int or x not in domains[k] for k, x in zip(relation.scope, row)):
                raise ValueError('ill-typed relation row')


def solve(domains, relations):
    """Natural join, with unmentioned variables expanded at the end."""
    validate(domains, relations)
    partials = [dict()]
    for relation in sorted(relations, key=lambda r: (len(r.rows), r.name)):
        following = []
        for partial in partials:
            for row in sorted(relation.rows):
                incoming = dict(zip(relation.scope, row))
                if all(k not in partial or partial[k] == value for k, value in incoming.items()):
                    following.append(dict(partial, **incoming))
        partials = following
    names = tuple(sorted(domains))
    answers = set()
    for partial in partials:
        missing = tuple(k for k in names if k not in partial)
        for values in product(*(sorted(domains[k]) for k in missing)):
            total = dict(partial, **dict(zip(missing, values)))
            answers.add(tuple(total[k] for k in names))
    return tuple(sorted(answers))


def enumerate_solutions(domains, relations):
    """Independent oracle: enumerate complete assignments; no partial join."""
    validate(domains, relations)
    names = tuple(sorted(domains))
    positions = {k: i for i, k in enumerate(names)}
    allowed = [(tuple(positions[k] for k in r.scope), set(r.rows)) for r in relations]
    answers = []
    for values in product(*(sorted(domains[k]) for k in names)):
        if all(tuple(values[i] for i in indices) in rows for indices, rows in allowed):
            answers.append(values)
    return tuple(answers)


def project(rows, indices):
    return tuple(sorted({tuple(row[i] for i in indices) for row in rows}))


def minimal_conflicts(domains, relations):
    """Inclusion-minimal inconsistent subsets; no minimum-cardinality claim."""
    conflicts = []
    for size in range(1, len(relations) + 1):
        for indices in combinations(range(len(relations)), size):
            chosen = frozenset(indices)
            if any(previous <= chosen for previous in conflicts):
                continue
            if not solve(domains, tuple(relations[i] for i in indices)):
                conflicts.append(chosen)
    return tuple(tuple(sorted(c)) for c in conflicts)


def decoder(observation, verdict):
    if len(observation) != len(verdict):
        raise ValueError('different carriers')
    values = {}
    for o, q in zip(observation, verdict):
        if o in values and values[o] != q:
            return None
        values[o] = q
    return values


def decoder_by_enumeration(observation, verdict):
    """Enumerate functions on observed values; do not inspect fibre pairs."""
    if len(observation) != len(verdict):
        raise ValueError('different carriers')
    observations = sorted(set(observation))
    values = sorted(set(verdict))
    for outputs in product(values, repeat=len(observations)):
        f = dict(zip(observations, outputs))
        if tuple(f[x] for x in observation) == tuple(verdict):
            return f
    return None


def dependency_order(nodes):
    """Structural acyclicity only; this cannot prove a mathematical premise."""
    by_id = {n['id']: n for n in nodes}
    if not nodes or len(by_id) != len(nodes):
        raise ValueError('empty or duplicate dependency population')
    for node in nodes:
        if node['kind'] not in ('assumption', 'theorem', 'hypothesis', 'finite-check'):
            raise ValueError('unknown dependency kind')
        if len(set(node['requires'])) != len(node['requires']) or not set(node['requires']) <= by_id.keys():
            raise ValueError('unknown or duplicate prerequisite')
        if node['kind'] == 'assumption' and node['requires']:
            raise ValueError('assumption has a derived prerequisite')
    finished, active, order = set(), set(), []
    def visit(key):
        if key in active:
            raise ValueError('circular logical dependency: ' + key)
        if key in finished:
            return
        active.add(key)
        for parent in sorted(by_id[key]['requires']):
            visit(parent)
        active.remove(key)
        finished.add(key)
        order.append(key)
    for key in sorted(by_id):
        visit(key)
    return tuple(order)


def conditional_on(nodes, key):
    """Transitive assumptions and hypotheses; not a truth certificate."""
    dependency_order(nodes)
    by_id = {n['id']: n for n in nodes}
    if key not in by_id:
        raise ValueError('unknown claim')
    found = set()
    def visit(k):
        if by_id[k]['kind'] in ('assumption', 'hypothesis'):
            found.add(k)
        for parent in by_id[k]['requires']:
            visit(parent)
    visit(key)
    return tuple(sorted(found))


def ambiguity_witness(observation, verdict):
    if len(observation) != len(verdict):
        raise ValueError('different carriers')
    for i in range(len(observation)):
        for j in range(i+1,len(observation)):
            if observation[i] == observation[j] and verdict[i] != verdict[j]:
                return (i,j)
    return None
