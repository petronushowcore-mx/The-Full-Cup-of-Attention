"""Finite example for "The Full Cup of Attention": viewpoint admissibility, veto verification, corridor.

Uses the published Delta E relational module (NC25-Delta-E @ 124d9c1, self_observation/relational.py)
for the natural join, the independent enumeration oracle, minimal conflicts and the factorisation
decoder. Everything else is direct enumeration over declared finite sets. Stdlib only.

Model (all values are integer codes in explicit catalogues):
  move  : 0 = keep holding (a), 1 = put down (b)
  world : 0 = cup does not burn, 1 = cup burns          (the identity learns of it only through its channel)
  body viewpoint      : put down always admitted; keep holding admitted iff world = 0  (fixed rule)
  identity viewpoint  : both moves admitted
  channel, two stages : the weakened stage gives one constant record, the full stage reads the world
  record 2            : produced by no world under the full channel (an inconsistent history)
Policy declared here (not imported): an UNKNOWN verdict of a mandatory viewpoint blocks the move (selectable).
An empty fibre has NO_BASIS and certifies no move (Definition 4 of the work).

Run: python cup_example.py            -> one summary line, exit 0 iff every check holds
     python cup_example.py --break N  -> applies mutation N; the named check must be the first red
     any other arguments              -> usage error, exit 2
"""
import sys
import types
from itertools import permutations, product
from pathlib import Path

VENDORED = Path(__file__).resolve().parent / 'deltae-124d9c1' / 'relational.py'
# compiled from the bytes of the enclosed file, so neither another copy nor a cached bytecode file is run in its place
relational = sys.modules['relational'] = types.ModuleType('relational')
relational.__file__ = str(VENDORED)
exec(compile(VENDORED.read_bytes(), str(VENDORED), 'exec'), relational.__dict__)
Relation, solve, enumerate_solutions = relational.Relation, relational.solve, relational.enumerate_solutions
minimal_conflicts, decoder = relational.minimal_conflicts, relational.decoder

A, B = 0, 1
WORLDS = (0, 1)
MOVES = (A, B)
DOMAINS = {'move': MOVES, 'world': WORLDS}


def model(mutation=None):
    body = {(A, 0), (B, 0), (B, 1)}
    identity = {(A, 0), (A, 1), (B, 0), (B, 1)}
    full = {0: 0, 1: 1}
    weak = {0: 0, 1: 0}
    if mutation == 1:          # body rule loosened: keep holding admitted in a burning world
        body.add((A, 1))
    if mutation == 2:          # "weakened" channel in fact still distinguishes the worlds
        weak = dict(full)
    if mutation == 3:          # body rule forbids putting down when the cup burns
        body.discard((B, 1))
    rel = {
        'body': Relation('body', ('move', 'world'), tuple(sorted(body))),
        'identity': Relation('identity', ('move', 'world'), tuple(sorted(identity))),
    }
    return rel, full, weak


MUTATION = None


def corridor(rel, viewpoints, world):
    """K(w): moves jointly admitted by the declared viewpoints in world w (natural join)."""
    pin = Relation('pin', ('world',), ((world,),))
    pins = () if MUTATION == 5 else (pin,)   # break 5: the world is not pinned in the join
    rows = solve(DOMAINS, tuple(rel[p] for p in viewpoints) + pins)
    names = tuple(sorted(DOMAINS))
    return frozenset(r[names.index('move')] for r in rows)


def oracle_corridor(rel, viewpoints, world):
    pin = Relation('pin', ('world',), ((world,),))
    rows = enumerate_solutions(DOMAINS, tuple(rel[p] for p in viewpoints) + (pin,))
    names = tuple(sorted(DOMAINS))
    return frozenset(r[names.index('move')] for r in rows)


def admitted(rel, viewpoint, world):
    """Moves the rule of one viewpoint admits in a world, read directly from its rows."""
    return {m for m in MOVES if (m, world) in rel[viewpoint].rows}


def folded(rel, order, world):
    """The rules intersected one by one in the given order."""
    out = set(MOVES)
    for p in order:
        out = admitted(rel, p, world) if MUTATION == 12 else out & admitted(rel, p, world)  # break 12: the last rule overrides
    return frozenset(out)


def certified(rel, viewpoints, channel, record):
    """Certified corridor for a record (Definition 4): the intersection over the compatible worlds, and nothing for an empty fibre."""
    fibre = [w for w in WORLDS if channel[w] == record]
    if not fibre and MUTATION != 8:           # break 8: no guard, the empty intersection is every move
        return frozenset()
    if MUTATION == 7:                         # break 7: union over the fibre instead of intersection
        return frozenset(set().union(*(corridor(rel, viewpoints, w) for w in fibre)))
    out = set(MOVES)
    for w in fibre:
        out &= corridor(rel, viewpoints, w)
    return frozenset(out)


def veto_status(rel, viewpoint, move, channel, record):
    """CONFIRMED / REFUTED / UNKNOWN / NO_BASIS for 'move is inadmissible for viewpoint'."""
    fibre = [w for w in WORLDS if channel[w] == record]
    if not fibre and MUTATION != 9:           # break 9: the no-basis case is not separated
        return 'NO_BASIS'
    admitted = {(move, w) in rel[viewpoint].rows for w in fibre}
    if admitted == {False}:
        return 'CONFIRMED'
    if admitted == {True}:
        return 'REFUTED'
    return 'UNKNOWN'


def selectable(rel, viewpoints, channel, record):
    """Moves the policy leaves: the veto of every viewpoint is REFUTED. CONFIRMED, UNKNOWN and NO_BASIS block."""
    return {m for m in MOVES if all(veto_status(rel, p, m, channel, record) == 'REFUTED' for p in viewpoints)}


def checks(mutation=None):
    rel, full, weak = model(mutation)
    both = ('body', 'identity')
    res = []

    # C1 the joint set of moves computed four ways: rules folded in either order, the join, the enumeration
    # oracle, and direct membership in the rows of both viewpoints
    direct = {w: frozenset(m for m in MOVES if all((m, w) in rel[p].rows for p in both)) for w in WORLDS}
    ok = all(folded(rel, order, w) == corridor(rel, both, w) == oracle_corridor(rel, both, w) == direct[w]
             for order in permutations(both) for w in WORLDS)
    res.append(('C1_joint_set_four_ways_any_order', ok))

    # C2 one move, two viewpoints, opposite answers: admissible for one and inadmissible for the other
    res.append(('C2_same_move_two_verdicts',
                (A, 1) in rel['identity'].rows and (A, 1) not in rel['body'].rows))

    # C3 full channel: veto on keep-holding confirmed in the burning world, refuted in the safe one;
    # the certified corridors are {b} and {a, b}
    res.append(('C3_full_channel_statuses_and_corridors',
                veto_status(rel, 'body', A, full, 1) == 'CONFIRMED'
                and veto_status(rel, 'body', A, full, 0) == 'REFUTED'
                and certified(rel, both, full, 1) == {B}
                and certified(rel, both, full, 0) == {A, B}))

    # C4 weakened channel: same record in both worlds -> UNKNOWN; the certified corridor and the moves the policy leaves are {b}
    status = veto_status(rel, 'body', A, weak, 0)
    res.append(('C4_weak_channel_status_corridor_policy',
                status == 'UNKNOWN' and certified(rel, both, weak, 0) == {B} == selectable(rel, both, weak, 0)))

    # C5 the body verdict on keep-holding does not factor through the weak channel (v3.0 Beta core, Theorem 115).
    # Shadowed by C4 (same model fact, a channel that does not separate the worlds); kept because it
    # recomputes that fact with the published Delta E decoder, independently of veto_status.
    verdict = tuple(int((A, w) in rel['body'].rows) for w in WORLDS)
    res.append(('C5_verdict_not_factored_by_weak_channel',
                decoder(tuple(weak[w] for w in WORLDS), verdict) is None
                and decoder(tuple(full[w] for w in WORLDS), verdict) is not None))

    # C6 dropping the body viewpoint from the computation admits keep-holding in the burning world.
    # Shadowed by C2 (it rests on the same two rows); kept because it states a distinct claim:
    # leaving a viewpoint out is not a verification and yields a false admission.
    true_k = corridor(rel, both, 1)
    dropped_k = corridor(rel, ('identity',), 1)
    res.append(('C6_dropped_viewpoint_false_admission', A in dropped_k and A not in true_k))

    # C7 the only minimal conflict is exactly the triple of the body's rule, keep-holding and the burning world
    rels = (rel['body'], rel['identity'],
            Relation('choose_a', ('move',), ((A,),)), Relation('burning', ('world',), ((1,),)))
    if mutation == 6:   # break 6: a second viewpoint that also vetoes keep-holding in the burning world
        rels = rels + (Relation('skin', ('move', 'world'), ((A, 0), (B, 0), (B, 1))),)
    conflicts = minimal_conflicts(DOMAINS, rels)
    res.append(('C7_only_minimal_conflict_is_the_triple', conflicts == ((0, 2, 3),)))

    # C8 the later stage of the channel can only enlarge the certified corridor (v3.0 Beta core, proof of Theorem 26).
    # Shadowed by C4 (break 7 reddens C4 first); kept as the separate monotonicity claim.
    ok = all(certified(rel, both, weak, weak[w]) <= certified(rel, both, full, full[w]) for w in WORLDS)
    res.append(('C8_refinement_only_enlarges', ok))

    # C9 a record that no world produces (an inconsistent history) has no basis and certifies no move;
    # without the empty-fibre clause of Definition 4 the empty intersection would certify every move
    corrupt = 2
    assert all(full[w] != corrupt for w in WORLDS)   # the fixture is in its class: no world produces it
    res.append(('C9_no_basis_certifies_nothing',
                all(veto_status(rel, p, m, full, corrupt) == 'NO_BASIS' for p in both for m in MOVES)
                and selectable(rel, both, full, corrupt) == set()
                and certified(rel, both, full, corrupt) == frozenset()))

    # C10 reversed admissibility: the identity forbids putting down when the cup burns. There the identity
    # alone leaves keep-holding, the body alone leaves putting down, and no move is common.
    reverse = {(A, 0), (B, 0), (A, 1)}
    if mutation == 10:  # break 10: the reversed rule still admits putting down in the burning world
        reverse.add((B, 1))
    rel_rev = dict(rel, identity=Relation('identity', ('move', 'world'), tuple(sorted(reverse))))
    res.append(('C10_reversed_rule_one_move_each_none_common',
                corridor(rel_rev, ('identity',), 1) == {A}
                and corridor(rel_rev, ('body',), 1) == {B}
                and corridor(rel_rev, both, 1) == frozenset()))

    # C11 a separate model of three layers: any two of them share a move, all three share none (the shape of ONTOS XII, 3.5, Case 1).
    # The only minimal conflict is the whole triple, so no pair shows the failure.
    moves = {'move': (0, 1, 2)}
    layers = {'p': (0, 1), 'q': (1, 2), 'r': (0, 2)}
    if mutation == 11:  # break 11: the third layer also admits the move the first two share
        layers['r'] = (0, 1, 2)
    three = tuple(Relation(n, ('move',), tuple((m,) for m in ms)) for n, ms in sorted(layers.items()))
    pairs_meet = all(solve(moves, (three[i], three[j])) for i, j in ((0, 1), (0, 2), (1, 2)))
    res.append(('C11_pairs_meet_triple_does_not',
                pairs_meet and not solve(moves, three) and minimal_conflicts(moves, three) == ((0, 1, 2),)))

    # C12 the body left out, both stages of the channel, every record that some world produces. Holding is then
    # certified everywhere. In the burning world the policy blocks it on either record as long as the body is still
    # asked, so the two answers disagree on both. Only the full record confirms the veto, on the constant one it is
    # UNKNOWN. Shadowed by C4 (break 2 reddens C4 first).
    offered = all(A in certified(rel, ('identity',), c, c[w]) for c in (weak, full) for w in WORLDS)
    blocked = all(A not in selectable(rel, both, c, c[1]) for c in (weak, full))
    res.append(('C12_dropped_body_offers_what_the_body_blocks',
                offered and blocked and veto_status(rel, 'body', A, full, full[1]) == 'CONFIRMED'
                and veto_status(rel, 'body', A, weak, weak[1]) == 'UNKNOWN'))

    # C13 the cup with the stricter identity rule of C10: on the constant record nothing is certified, and
    # without the body only keep-holding is left in the burning world. Shadowed by C10 (break 10).
    res.append(('C13_reversed_rule_weak_channel',
                certified(rel_rev, both, weak, 0) == frozenset() and corridor(rel_rev, ('identity',), 1) == {A}))
    return res


def horizon_checks(mutation=None):
    """A separate two-step model: one common first move, a legal two-step trajectory for each viewpoint, no common one."""
    first = ('x',)
    second = ('p', 'q')
    body = {('x', 'p')}
    identity = {('x', 'q')} if mutation != 4 else {('x', 'q'), ('x', 'p')}
    trajectories = set(product(first, second))
    if mutation == 13:  # break 13: the second step the identity needs is not on the carrier
        trajectories.discard(('x', 'q'))
    body, identity = body & trajectories, identity & trajectories
    step_one = {t[0] for t in body} & {t[0] for t in identity}
    return [('H1_common_first_move_no_common_two_step_trajectory', bool(step_one) and not body & identity)]


# break -> (check that must be the first red, shadowed checks that must also be red)
EXPECTED = {1: ('C2_same_move_two_verdicts', {'C6_dropped_viewpoint_false_admission'}),
            2: ('C4_weak_channel_status_corridor_policy', {'C5_verdict_not_factored_by_weak_channel',
                                                   'C12_dropped_body_offers_what_the_body_blocks'}),
            3: ('C3_full_channel_statuses_and_corridors', set()),
            4: ('H1_common_first_move_no_common_two_step_trajectory', set()),
            5: ('C1_joint_set_four_ways_any_order', set()),
            6: ('C7_only_minimal_conflict_is_the_triple', set()),
            7: ('C4_weak_channel_status_corridor_policy', {'C8_refinement_only_enlarges'}),
            8: ('C9_no_basis_certifies_nothing', set()),
            9: ('C9_no_basis_certifies_nothing', set()),
            10: ('C10_reversed_rule_one_move_each_none_common', {'C13_reversed_rule_weak_channel'}),
            11: ('C11_pairs_meet_triple_does_not', set()),
            12: ('C1_joint_set_four_ways_any_order', set()),
            13: ('H1_common_first_move_no_common_two_step_trajectory', set())}


def main(argv):
    global MUTATION
    if argv and not (len(argv) == 2 and argv[0] == '--break' and argv[1] in map(str, EXPECTED)):
        print(f'usage: cup_example.py [--break N], N from 1 to {max(EXPECTED)}', file=sys.stderr)
        return 2
    mutation = int(argv[1]) if argv else None
    MUTATION = mutation
    res = checks(mutation) + horizon_checks(mutation)
    reds = [name for name, ok in res if not ok]
    if mutation is None:
        print(f'cup_example: {len(res) - len(reds)}/{len(res)} checks hold' + (f'; red: {reds}' if reds else ''))
        return 0 if not reds else 1
    want, shadowed = EXPECTED[mutation]
    # first-red rule: the named check is the first red; each disclosed shadowed check is red too
    first = reds[0] if reds else None
    good = first == want and shadowed <= set(reds)
    print(f'break {mutation}: reds={reds} expected_first={want} shadowed={sorted(shadowed)} '
          f'-> {"BITES" if good else "DOES NOT BITE"}')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
