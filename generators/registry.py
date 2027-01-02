"""Stable engine slots. The Cardputer skips retired score packages."""
from pathlib import Path
from importlib import import_module
from muse.arrangement import BassCosts, PermutationRows, VoiceWeights, APPROACHES, BASS_PARTS, rhythm_mask
from muse.song import Figures, KEYS, Song

from muse.performance import (Breakbeat, FramePattern, Groove, Metal, Swell,
                              MODES, VARIATIONS, DRUMS, HOLD, NOISE)
import json


CATALOG = (
    ('trance', 'Trance', 136, ('trance_melody', 'rising_motif', 'trance_arp')),
    ('synthwave', 'Synthwave', 110, ('night_melody', 'retro_motif', 'neon_sequence')),
    ('darksynth', 'Darksynth', 128, ('red_shift', 'dead_channel', 'razor_grid')),
    ('electro_funk', 'Electro-funk', 112, ('pocket_circuit', 'brass_circuit', 'clockwork_boogie')),
    ('eighties_pop', '80s pop', 120, ('static_relay', 'chrome_bells', 'sky_signal')),
    ('seventies', '70s Synth', 106, ('ion_tide', 'motor_city', 'solar_crown')),
    ('chiptune', 'Chiptune', 150, ('game_melody', 'chip_motif', 'pulse_arps')),
    ('berlin_school', 'Berlin school', 110, ('open_melody', 'evolving_cell', 'step_sequence')),
    ('ambient', 'Ambient', 64, ('night_ferry', 'tape_garden', 'sparse_ripples')),
    ('progressive_techno', 'Progressive Techno', 126, ('twin_halos', 'night_train', 'tidal_lock')),
    ('big_beat', 'Big Beat', 128, ('switchyard', 'redline', 'crate_digger')),
    ('idm', 'IDM', 112, ('fault_lattice', 'sun_print', 'pinwheel')),
    ('industrial', 'Industrial', 124, ('drop_hammer', 'live_wire', 'scrap_logic')),
    ('experimental', 'Experimental', 96, ('leaf_circuit', 'prism_ladder', 'oxide_veil')),
    ('noise', 'Noise', 102, ('black_salt', 'sun_bleed', 'grid_fault')),
    ('hip_hop', 'Hip-hop', 94, ('cellar_tape', 'cold_aerial', 'cuttings')),
    ('dub', 'Dub', 80, ('version_pressure', 'digital_yard', 'orbital_drift')),
    ('psychedelic_fusion', 'Psychedelic Fusion', 120, ('glass_gecko', 'moon_pool', 'phase_probe')),
    ('baroque', 'Baroque', 110, ('counter_melody', 'baroque_motif', 'broken_chords')),
    ('percussion', 'Percussion', 96, ('change_ringing', 'taiko_procession', 'djembe_circle')),
    ('film', 'Film scores', 84, ('dead_letter', 'far_beacon', 'tidal_clock')),
    ('minimalism', 'Minimalism', 108, ('folding_light', 'iron_dance', 'still_water')),
    ('thrash_metal', 'Thrash Metal', 165, ('iron_oath', 'pit_ritual', 'wire_fault')),
    ('english_folk', 'English folk', 94, ('mill_green', 'chalk_down', 'field_study')),
    ('sacred', 'Sacred', 92, ('cloister', 'cathedral', 'sanctuary')),
    ('retired.post_punk', 'Post-punk', 130, ('angular_line', 'bass_hook', 'sharp_sequence')),
    ('retired.space_rock', 'Space rock', 96, ('drifting_line', 'orbit_motif', 'space_pulse')),
    ('retired.goth', 'Goth', 112, ('dark_drive', 'shadow_melody', 'goth_sequence')),
    ('prog_rock', 'Prog Rock', 112, ('seventh_gear', 'glass_atlas', 'rotary_engine')),
    ('jungle', 'Jungle', 168, ('black_canopy', 'night_thermals', 'sound_system')),
    ('space_rock', 'Space Rock', 112, ('solar_convoy', 'gravity_well', 'carrier_wave')),
    ('radiophonic', 'Radiophonic', 96, ('silvering', 'signal_box', 'paper_satellites')),
    ('space_disco', 'Space Disco', 126, ('mirrorball_orbit', 'laser_parade', 'zero_g_ballroom')),
    ('synth_prog', 'Synth Prog', 107, ('black_relay', 'pressure_front', 'red_horizon')),
    ('weightless', 'Weightless', 140, ('orbital_estates', 'jade_architecture', 'empty_megacity')),
)
GENRES = tuple((package, files) for package, _, _, files in CATALOG)
PROFILES = tuple((label, bpm) for _, label, bpm, _ in CATALOG)

def menu_header():
    slots = [str(i) for i, (package, _) in enumerate(GENRES)
             if not package.startswith("retired.")]
    return "static const uint8_t menuGenres[] = {" + ", ".join(slots) + "};\n"


def scores():
    return tuple(tuple(import_module(f"generators.{genre}.{name}").score
                       for name in names) for genre, names in GENRES)

def harmony_tables():
    """Reindex Muse states by chord and prove each phrase has a legal path."""
    import muse
    from experiments.compact_c.rules import harmony, harmony_vamp, harmony_drive
    tables = {}
    for approach, rule in zip(("melody", "motif", "arpeggio"),
                              (harmony, harmony_vamp, harmony_drive)):
        model = muse.compose(rule, 0)
        if sorted(model.events) != list(range(5)):
            raise ValueError("compact harmony needs one state per chord")
        rows = [[0.0] * 5 for _ in range(5)]
        for i, row in enumerate(model.transitions):
            for j, probability in row:
                rows[model.events[i]][model.events[j]] += probability
        tables[approach] = rows
    return tables

def check_path(score, rows):
    reachable = {0}
    for goal in score.chord_goals[1:] + (1,):
        reachable = {j for i in reachable for j, p in enumerate(rows[i])
                     if p and goal in (0, j + 1)
                     and (i != j or score.settings.chord_repeats != -2)}
        if not reachable:
            raise ValueError(f"{score.name} cannot reach its required chords")

def c_header(groups=None, profiles=None):
    if groups is None:
        groups = tuple(scripts())
    lines = ["/* Generated from generators/ by experiments/compact_c/build.py. */",
             "static const Arrangement arrangements[MUSIC_GENRE_COUNT][3]={"]
    tables = harmony_tables()
    for group in groups:
        entries = []
        for script in group:
            score = script.score
            check_path(score, tables[score.approach])
            goals = ",".join(map(str, score.chord_goals))
            notes = ",".join(map(str, score.melody_goals))
            settings = score.settings
            entries.append(
                f'{{"{score.name}",{APPROACHES[score.approach]},'
                f'0x{rhythm_mask(score.lead):02x},0x{rhythm_mask(score.bass):02x},'
                f'{score.chord_every},{score.shape},{BASS_PARTS[score.bass_part]},{score.center},'
                f'0x{rhythm_mask(score.lead_variation):02x},0x{rhythm_mask(score.bass_variation):02x},{{{goals}}},{{{notes}}},'
                f'{settings.leap},{settings.repeats},{settings.steps},{settings.all_bars},'
                f'{settings.chord_repeats},{settings.fifths}}}'
            )
        lines.append(" {" + ",".join(entries) + "},")
    lines.extend(["};", "static const float chord_weights[3][5][5]={"])
    for approach, kind in APPROACHES.items():
        lines.append(f" [{kind}]={{")
        for row in tables[approach]:
            lines.append("  {" + ",".join(f"{p:.9e}f" for p in row) + "},")
        lines.append(" },")
    lines.append("};")
    lines.extend(phrase_header(groups, profiles))
    return "\n".join(lines + [""])


def scripts():
    for package, files in GENRES:
        if len(files) != 3:
            raise ValueError(f"{package} needs three scores")
        yield tuple(import_module(f"generators.{package}.{name}") for name in files)


def array(values):
    return "{" + ",".join(map(str, values)) + "}"


def pattern(line, length):
    if len(line) != length or set(line) - set("x."):
        raise ValueError(f"Expected {length} steps in {line!r}")
    return rhythm_mask(line)


def compile_forms(song, lines, prefix):
    from muse.sections import LETTERS
    from dataclasses import replace
    # The old D only simplified bass when a pulse pattern was present.
    letters = dict(LETTERS)
    if not song.pulses:
        letters["D"] = replace(letters["D"], bass="normal")
    parts, forms = {}, []
    for i, form in enumerate(song.forms):
        named = not isinstance(form, str)
        sequence = form if named else tuple(letters[ch] for ch in form)
        label = " / ".join(s.name for s in sequence) if named else form
        order = [parts.setdefault(s, len(parts)) for s in sequence]
        if len(parts)>256:
            raise ValueError("Use at most 256 distinct sections per song")
        name = f"{prefix}_order_{i}"
        lines.append(f"static const uint8_t {name}[]={array(order)};")
        forms.append(array([json.dumps(label), sum(s.bars for s in sequence), name, int(named)]))
    rows = []
    for part in parts:
        m = part.melody
        rows.append(array([part.bars, len(m.order), array(m.order), m.direction, m.offset, m.rotate,
                           m.descend, rhythm_mask(part.keep), rhythm_mask(part.add),
                           part.shift, part.attacks, int(part.build),
                           ("normal", "roots", "double", "off").index(part.bass),
                           ("full", "kick", "off").index(part.drums), part.distortion,
                           json.dumps(part.picking) if part.picking else "0"]))
    lines.append(f"static const SongSection {prefix}_parts[]={array(rows)};")
    lines.append(f"static const SongForm {prefix}_forms[]={array(forms)};")
    return [prefix + "_parts", len(forms), prefix + "_forms"]


def note_source(script):
    """Resolve the score's source, including the original script spellings."""
    bindings = (("source", (Song, Figures, PermutationRows)),
                ("song", (Song,)), ("figures", (Figures,)),
                ("permutation_rows", (PermutationRows,)))
    declared = [(name, types) for name, types in bindings if hasattr(script, name)]
    if not declared:
        return None
    if len(declared) > 1:
        raise ValueError("Choose one note source. Found " +
                         ", ".join(name for name, _ in declared))
    name, types = declared[0]
    value = getattr(script, name)
    if not isinstance(value, types):
        raise ValueError(f"Use {name} with " + ", ".join(t.__name__ for t in types))
    return value


def compile_song(song, script, lines, prefix):
    if bool(song.pulses) != script.performance.pulse_bass:
        raise ValueError("Use pulse_bass exactly when supplying pulses")
    if hasattr(script, "contour") or hasattr(script, "entries"):
        raise ValueError("Song supplies its own contour and entries")
    if any(script.score.chord_goals[1:]) and set(song.chord_lengths) != {script.score.chord_every}:
        raise ValueError("Variable chord lengths require an open progression")
    first, routes = song.theme.routes()
    fields = [first, array(map(array, routes))]
    for kind, values, c_type in (
            ("keys", [KEYS.index(k) for k in song.keys], "uint8_t"),
            ("lengths", song.chord_lengths, "uint8_t"),
            ("rhythms", list(map(rhythm_mask, song.rhythms)), "uint8_t"),
            ("pulses", list(map(json.dumps, song.pulses)), "char *const")):
        if not values:
            fields.extend((0, 0))
            continue
        name = prefix + "_" + kind
        lines.append(f"static const {c_type} {name}[]={array(values)};")
        fields.extend((len(values), name))
    fields.extend(compile_forms(song, lines, prefix))
    fields.append(sum(1 << note for note in song.lead_pitch_classes))
    lines.append(f"static const SongPlan {prefix}_song={array(fields)};")
    return "&" + prefix + "_song"


def compile_figures(book, script, lines, prefix):
    """Compile the written contour once per line, sharing identical bars."""
    if not hasattr(script, "contour"):
        raise ValueError("Figures needs a contour(bar, step, line)")
    bars, sequence = {}, []
    for line in book.lines:
        for bar in range(script.performance.bars):
            notes = tuple(script.contour(bar, step, line) for step in range(8))
            if any(type(n) is not int or abs(n) > 17 for n in notes):
                raise ValueError(f"Invalid scale offset in {script.__name__}")
            sequence.append(bars.setdefault(notes, len(bars)))
    lines.append(f"static const int8_t {prefix}_bars[][8]={array(map(array, bars))};")
    lines.append(f"static const uint8_t {prefix}_order[]={array(sequence)};")
    fields = [len(book.lines), book.bars_per_part, prefix + "_bars", prefix + "_order"]
    for label, values, kind in (
            ("keys", [KEYS.index(k) for k in book.keys], "uint8_t"),
            ("lead", list(map(rhythm_mask, book.rhythms)), "uint8_t"),
            ("bass", list(map(rhythm_mask, book.bass)), "uint8_t"),
            ("forms", list(map(json.dumps, book.forms)), "char *const")):
        name = prefix + "_" + label
        lines.append(f"static const {kind} {name}[]={array(values)};")
        fields.extend((len(values), name))
    lines.append(f"static const Figures {prefix}_figures={array(fields)};")
    return "&" + prefix + "_figures"


def compile_voice_leading(script, lines, prefix):
    """Only scores solving two parts need a table of intervals."""
    bass = script.score.bass_part
    name = prefix + "_voices"
    if bass == "octave canon" or hasattr(script, "counterpoint"):
        w = getattr(script, "voice_leading", VoiceWeights())
        if not isinstance(w, VoiceWeights):
            raise ValueError("Use VoiceWeights with a known lower part")
        def intervals(other):
            return array([w.perfect, other, other, 1, 1, other, other,
                          w.perfect, 1, 1, other, other])
        data = array([w.contrary, w.similar, w.parallel_perfect, w.too_close,
                      w.separation, array([intervals(w.accented_dissonance), intervals(w.passing)])])
        lines.append(f"static const VoiceWeights {name}={data};")
        return "&" + name, "0"
    if bass in ("contrary answer", "complete triads"):
        costs = getattr(script, "voice_leading", None)
        if not isinstance(costs, BassCosts):
            raise ValueError("Supply BassCosts for a solved bass")
        p, d = costs.perfect, costs.dissonance
        data = array([costs.centre, costs.separation, costs.variation, costs.leap_after,
                      costs.leap, costs.repeat, costs.similar, costs.parallel_perfect,
                      array([p, d, d, 0, 0, d, d, p, 0, 0, d, d])])
        lines.append(f"static const BassCosts {name}={data};")
        return "0", "&" + name
    if hasattr(script, "voice_leading"):
        raise ValueError("Voice leading needs a second part to solve")
    return "0", "0"


def compile_permutation_rows(plan, lines, prefix):
    if not isinstance(plan, PermutationRows):
        raise ValueError("Use permutation_rows = PermutationRows(...)")
    rounds = tuple(range(len(plan.notes)))
    path = [rounds]
    visited = {rounds}
    budget = 120_000

    def close_block():
        nonlocal budget
        for move in plan.changes:
            if not budget:
                return False
            budget -= 1
            candidate = list(path[-1])
            for place in move:
                candidate[place-1], candidate[place] = candidate[place], candidate[place-1]
            row = tuple(candidate)
            if len(path) == plan.rows:
                if row == rounds:
                    return True
            elif row not in visited:
                path.append(row)
                visited.add(row)
                if close_block():
                    return True
                visited.remove(path.pop())
        return False

    if not close_block():
        raise ValueError("No fallback block found. Try a different row count or more changes")
    name = prefix + "_permutations"
    moves = [sum(1 << (place-1) for place in move) for move in plan.changes]
    packed = [sum(note << (3*i) for i, note in enumerate(row)) for row in path]
    lines.append(f"static const uint32_t {name}_fallback[]={array(packed)};")
    lines.append(f"static const PermutationPlan {name}=" + array([
        len(plan.notes), plan.rows, plan.gap, len(moves), array(plan.notes),
        array(moves), name + "_fallback",
    ]) + ";")
    return "&" + name


def phrase(script, lines, prefix):
    p = script.performance
    source = note_source(script)
    song = source if isinstance(source, Song) else None
    book = source if isinstance(source, Figures) else None
    permutations = "0"
    has_permutations = isinstance(source, PermutationRows)
    if has_permutations:
        if (any(hasattr(script, name) for name in ("entries", "contour", "counterpoint"))
                or p.pulse_bass or p.bass_runs or p.tape or p.pad or p.hold != "none"):
            raise ValueError("Permutation rows supply the pitches and note gates")
        permutations = compile_permutation_rows(source, lines, prefix)
    if script.score.bass_part == "octave canon" and (
            p.pulse_bass or p.bass_runs or p.tape or p.hold != "none"):
        raise ValueError("The canon needs independent, unmodified note gates")
    if script.score.bass_part in ("contrary answer", "complete triads"):
        score = script.score
        if (book is not None or has_permutations
                or any(hasattr(script, name) for name in ("entries", "counterpoint", "contour"))
                or p.pulse_bass or p.bass_runs or p.tape or p.hold != "none"):
            raise ValueError("Solved bass needs independent gates and an unmodified subject")
        if score.bass_part == "complete triads":
            if (score.approach != "arpeggio" or song is not None
                    or score.lead != "xxxxxxxx" or score.lead_variation != score.lead
                    or score.bass != "x.x.x.x." or score.bass_variation != score.bass
                    or score.settings.repeats or score.settings.leap > 11):
                raise ValueError("Complete triads need two distinct arpeggio notes per bass note")
        elif score.approach != "motif" or song is None:
            raise ValueError("A contrary answer needs a motif and a Song subject")
    duet = "0"
    if hasattr(script, "counterpoint"):
        if (source is not None or hasattr(script, "entries") or
                p.pulse_bass or p.bass_runs or p.tape or p.hold != "none"):
            raise ValueError("Counterpoint supplies both voices' rhythms and ties")
        duet = prefix + "_duet"
        pairs = script.counterpoint.pairs
        def rhythm(line):
            return array([rhythm_mask(line), rhythm_mask(line.replace("x", ".").replace("-", "x"))])
        rows = [array([rhythm(a), rhythm(b)]) for a, b in pairs]
        lines.append(f"static const RhythmPair {duet}_pairs[]={array(rows)};")
        lines.append(f"static const Duet {duet}={array([len(pairs), duet + '_pairs'])};")
        duet = "&" + duet
    entries = contour = runs = "0"
    if hasattr(script, "entries"):
        entries = prefix + "_entries"
        rhythms = []
        for bar in range(p.bars):
            line = script.entries(bar)
            if len(line) != 8 or set(line) - set("x-.") or line.startswith("-") or ".-" in line:
                raise ValueError(f"Invalid entries in {script.__name__}, bar {bar+1}")
            if "-" in line:
                if p.hold != "none" or p.tape or script.score.bass_part == "octave canon":
                    raise ValueError("Written ties need independent lead gates")
                masks = (book.rhythms if book is not None else
                         (script.score.lead, script.score.lead_variation))
                for i in range(7):
                    if line[i:i+2] == "x-" and any(mask[i] != "x" for mask in masks):
                        raise ValueError(f"Lead rhythm removes tied attack in bar {bar+1}")
            ties = sum(1 << i for i, ch in enumerate(line) if ch == "-")
            rhythms.append(array([rhythm_mask(line), ties]))
        lines.append(f"static const Rhythm {entries}[]={array(rhythms)};")
    figures = "0"
    if book is not None:
        figures = compile_figures(book, script, lines, prefix)
    elif hasattr(script, "contour"):
        contour = prefix + "_notes"
        notes = []
        for bar in range(p.bars):
            for step in range(8):
                value = script.contour(bar, step)
                if value is not None and (type(value) is not int or abs(value) > 17):
                    raise ValueError(f"Invalid contour in {script.__name__}")
                notes.append(127 if value is None else value)
        lines.append(f"static const int8_t {contour}[]={array(notes)};")
    if p.bass_runs:
        runs = prefix + "_runs"
        rows = script.descents + script.answers
        if len(script.descents) != 3 or len(script.answers) != 3 or any(
                len(row) != 8 or any(type(n) is not int or not 0 <= n <= 7 for n in row)
                for row in rows):
            raise ValueError("Expected three descents and three answers of eight degrees")
        lines.append(f"static const uint8_t {runs}[][8]={array(map(array, rows))};")
    return array([*p.tempo, array(MODES.index(m) for m in p.modes), p.bars,
                  VARIATIONS.index(p.variation), int(p.octave_lift), entries, contour, runs,
                  compile_song(song, script, lines, prefix) if song is not None else "0", figures, duet,
                  *compile_voice_leading(script, lines, prefix), permutations])


def phrase_header(groups, profiles):
    lines = ["static const Profile profiles[]={"]
    for label, bpm in (PROFILES if profiles is None else profiles):
        lines.append(array([json.dumps(label), bpm]) + ",")
    lines.append("};")
    rows = []
    for i, group in enumerate(groups):
        rows.append(array(phrase(s, lines, f"phrase_{i}_{j}") for j, s in enumerate(group)))
    return lines + ["static const Phrase phrases[][3]={", ",\n".join(rows), "};"]


def patch_key(script, name, role):
    if name.endswith(".mood"):
        return ((Path(script.__file__).resolve().parent / name).resolve(), role)
    return name


def patch_pools(groups=None):
    """Keep the first bank in its original slot for reproducible seeded voices."""
    if groups is None:
        groups = tuple(scripts())
    pools, choices = [], []

    def resolve(script, pair):
        if isinstance(pair, str):
            return pair
        # Each role needs independent oscillator and envelope state.
        return tuple(patch_key(script, name, role)
                     for role, name in zip(("lead", "bass"), pair))

    def bank(name):
        return [(f"{name}_lead_{i}", f"{name}_bass_{i}") for i in range(3)]

    for group in groups:
        voices = [resolve(s, s.performance.voices) for s in group]
        default = next((v for v in voices if isinstance(v, str)), None)
        pools.append(bank(default) if default else voices)

    for group in groups:
        row = []
        for script in group:
            voices = resolve(script, script.performance.voices)
            if script.performance.other_pairs:
                pairs = [voices] + [resolve(script, pair) for pair in script.performance.other_pairs]
                if pairs not in pools:
                    pools.append(pairs)
                row.append((pools.index(pairs), -2))
            elif isinstance(voices, str):
                pairs = bank(voices)
                if pairs not in pools:
                    pools.append(pairs)
                row.append((pools.index(pairs), -1))
            else:
                for i, pairs in enumerate(pools):
                    if voices in pairs:
                        row.append((i, pairs.index(voices)))
                        break
                else:
                    # A fixed pair in an otherwise random bank.
                    row.append((len(pools), 0))
                    pools.append([voices] * 3)
        choices.append(row)
    if len(pools) > 256:
        raise ValueError("Too many instrument pools")
    return pools, choices


def steel_table(script):
    phrases = script.steel_phrases
    if not isinstance(script.performance.drums, Metal) or not 2 <= len(phrases) <= 16:
        raise ValueError("Use 2 to 16 steel phrases with Metal percussion")
    rows = []
    for pair in phrases:
        if len(pair) != 2 or any(set(bar) - set(".xX") for bar in pair):
            raise ValueError("Expected two bars of steel hits using . x X")
        attacks = array(pattern(bar.lower(), 16) for bar in pair)
        accents = array(pattern(bar.replace("x", ".").lower(), 16) for bar in pair)
        rows.append(array([attacks, accents]))
    return array(rows)


def steel_name(script):
    return script.__name__.replace(".", "_") + "_steel"


def repeated_mask(line, stroke="x"):
    # Expand to the common four-bar cycle at build time.
    return hex(sum(1 << i for i, c in enumerate(line * (32 // len(line))) if c == stroke)) + "u"


def drum_table(drums):
    if isinstance(drums, Groove):
        return array([repeated_mask(drums.kick), repeated_mask(drums.snare),
                      repeated_mask(drums.snare, "o"), repeated_mask(drums.hats),
                      repeated_mask(drums.hats, "o"), drums.kick_level, drums.snare_level,
                      drums.ghost_level, drums.hat_level, drums.soft_hat, drums.mix,
                      drums.sweep, int(drums.duck)])
    if isinstance(drums, FramePattern):
        return array([repeated_mask(drums.centre), repeated_mask(drums.rim), drums.lilt, drums.mix])
    if isinstance(drums, Metal):
        phase = round(drums.frequency * 2**32 / 48000)
        return array([phase, drums.sweep, int(drums.rotate), drums.fill_every, drums.level,
                      drums.decay, drums.ghost, drums.tap, drums.hat, drums.mix])
    raise ValueError("Expected a written drum part")


def compile_hits(part):
    return compile_hit_rules(part.hits)


def compile_hit_rules(hits):
    rows = []
    for h in hits:
        mask = sum(1 << i for i in set(h.steps))
        rows.append(array([hex(mask) + "u", h.level, h.ramp, min(h.steps), h.cycle,
                           h.every, "DRUM_" + h.drum.upper(), "ROTATE_" + h.rotate.upper(),
                           "WHEN_" + h.chance.upper()]))
    return array(rows)


def breakbeat_table(part, name, tables):
    def hit_table(rule_name, rules):
        if not rules:
            return "0"
        tables[rule_name] = f"static const DrumHit {rule_name}[]={compile_hit_rules(rules)};\n"
        return rule_name

    hits = hit_table(name + "_hits", part.hits)
    form = "0"
    if part.form:
        form = name + "_form"
        sections = []
        phrases = {}
        for section in part.form:
            if section.phrases not in phrases:
                bank = f"{name}_phrases_{len(phrases)}"
                phrases[section.phrases] = bank
                rows = [array([hit_table(f"{bank}_{i}", rules), len(rules)])
                        for i, rules in enumerate(section.phrases)]
                tables[bank] = f"static const DrumPhrase {bank}[]={array(rows)};\n"
            sections.append(array([phrases[section.phrases], section.bars, len(section.phrases)]))
        tables[form] = f"static const DrumSection {form}[]={array(sections)};\n"
    return array([hits, len(part.hits), part.sweep, part.phrase_bars, part.wow,
                  part.flutter, part.mix, form, sum(section.bars for section in part.form)])


def dynamics_curve(value):
    if isinstance(value, Swell):
        return array([8 * value.rise, 8 * value.fall, value.floor, value.peak - value.floor])
    return array([0, 0, value, 0])


def playback(script, choice, parts=None):
    p = script.performance
    fx = p.effects
    stages = {"saturation": 1, "tremolo": 2, "chorus": 3, "phaser": 3, "echo": 4, "reverb": 5, "patch": 6}
    order = fx.order
    if fx.patch and not order:
        order = tuple(name for name in ("patch", "saturation", "tremolo", "chorus", "phaser", "echo", "reverb")
                      if getattr(fx, name))
    order = array([stages[name] for name in order] + [0])
    route = ("lead", "bass", "drums", "master").index(fx.route)
    ride = "(const float[])"+array(fx.ride) if fx.ride else "0"
    loop = [round(t * 4000) for t in (fx.loop_seconds or (0, 0))]
    feedback = p.tape_feedback if p.tape else fx.feedback
    effects = array([fx.chorus, fx.phaser, fx.echo, fx.reverb, fx.tremolo,
                     fx.saturation, fx.dotted, fx.tremolo_beats, int(fx.bass_drive),
                     int(fx.slow_sweep), fx.echo_mix, fx.reverb_mix, route, order, *feedback, fx.mix,
                     repeated_mask(fx.throws or "xxxxxxxx"), ride, len(fx.ride), fx.damping, *loop,
                     fx.bend.amount if fx.bend else 0, fx.bend.every if fx.bend else 0,
                     fx.reverb_decay])
    hits = [0, 0, 0]
    if isinstance(p.drums, Metal):
        steel = "." * 16 if hasattr(script, "steel_phrases") else script.steel
        hits = [pattern(line, 16) for line in (script.kick, script.snare, steel)]
    table, count = "0", 0
    if hasattr(script, "steel_phrases"):
        table, count = steel_name(script), len(script.steel_phrases)
    beat = array([*(pattern(line, 16) for line in
                    (p.kick, p.snare, p.hats, p.kick_fill, p.snare_fill)),
                  *p.hat_levels, p.sweep, int(p.roll), p.swing])
    chops = json.dumps(p.chops) if p.chops != "." * 16 else "0"
    pointers = ["0"] * 4
    kit = p.drums
    if not isinstance(kit, str):
        # Identical parts share a single flash-resident table.
        if parts is None:
            parts = {}
        name = parts.setdefault(kit, "drum_part_" + str(len(parts)))
        pointers[(Groove, FramePattern, Breakbeat, Metal).index(type(kit))] = "&" + name
        kit = "none"
    return array([*choice, *p.gains, "KIT_" + kit.upper(), HOLD.index(p.hold),
                  dynamics_curve(p.dynamics), NOISE.index(p.noise), int(p.tape),
                  *(round(seconds * 4000) for seconds in p.tape_seconds),
                  int(p.pulse_bass), array(hits), table, count, beat, *pointers, chops, effects, p.mix_level,
                  p.pad.level if p.pad else 0, int(bool(p.pad and p.pad.voicing == "seventh")),
                  repeated_mask(p.pad.bars) if p.pad else 0])


def playback_header(groups=None):
    if groups is None:
        groups = tuple(scripts())
    _, choices = patch_pools(groups)
    tables = {}
    for group in groups:
        for script in group:
            if hasattr(script, "steel_phrases"):
                name = steel_name(script)
                tables[name] = f"static const SteelPhrase {name}[]={steel_table(script)};\n"
    parts = {}
    rows = [array(playback(s, choice, parts) for s, choice in zip(group, row))
            for group, row in zip(groups, choices)]
    for part, name in parts.items():
        if isinstance(part, Breakbeat):
            data = breakbeat_table(part, name, tables)
        else:
            data = drum_table(part)
        tables[name] = f"static const {type(part).__name__} {name}={data};\n"
    return ("#pragma once\nenum " + array("KIT_" + k.upper() for k in DRUMS)
            + ";\n" + "".join(tables.values()) + "static const Playback performances[][3]={\n" + ",\n".join(rows) + "\n};\n")
