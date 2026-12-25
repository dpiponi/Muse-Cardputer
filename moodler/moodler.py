#!/usr/bin/env python3
"""Small Moodler template compiler. Patch files are parsed, never executed."""

import argparse
import ast
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Only trusted native modules installed in the project may generate C.
SUPPORTED = {p.stem for p in (ROOT / "modules").glob("*.msl")
             if re.fullmatch(r"[a-z][a-z0-9_]*", p.stem)}
# Keep C strings and comments intact while qualifying state fields.
TOKEN = re.compile(
    r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[A-Za-z_]\w*|\s+|.)',
    re.S,
)
IDENT = re.compile(r"^[A-Za-z_]\w*$")


class Error(Exception):
    """Invalid patch or unsupported module template."""


def extract_function(text, name):
    match = re.search(r"\bvoid\s+" + name + r"\s*\(", text)
    if not match:
        raise Error("template missing " + name)
    start = text.index("(", match.start())
    depth = 1
    end = start + 1
    while depth and end < len(text):
        depth += (text[end] == "(") - (text[end] == ")")
        end += 1
    if depth:
        raise Error(f"Unclosed parameter list for {name}")
    args = text[start + 1 : end - 1]
    brace = text.find("{", end)
    if brace < 0:
        raise Error(f"Missing body for {name}")
    depth = 1
    body_end = brace + 1
    while depth and body_end < len(text):
        depth += (text[body_end] == "{") - (text[body_end] == "}")
        body_end += 1
    if depth:
        raise Error("unbalanced function body")
    return match.start(), args, text[brace + 1 : body_end - 1]


def qualify_state_fields(body, state):
    parts = TOKEN.findall(body)
    result = []
    previous = ""
    for token in parts:
        if IDENT.match(token) and token in state and previous not in (".", "->"):
            token = "s->" + token
        result.append(token)
        if not token.isspace() and not token.startswith(("//", "/*")):
            previous = token
    return "".join(result)


def read_template(name):
    """Read one .msl module and identify its state, input ports and outputs."""
    if name not in SUPPORTED:
        raise Error(f"Unknown module {name}")
    text = (ROOT / "modules" / f"{name}.msl").read_text()
    includes = re.findall(r'^\s*#pragma\s+include\s+"([^"]+)"', text, re.M)
    links = re.findall(r'^\s*#pragma\s+link\s+"([^"]+)"', text, re.M)
    text = re.sub(r"^\s*#pragma[^\n]*", "", text, flags=re.M)
    text = re.sub(r"^\s*#if\s+0\s*\n.*?^\s*#endif[^\n]*", "", text, flags=re.M | re.S)
    text = re.sub(
        r'__attribute__\s*\(\((?:normal|colour)\((?:"[^"]*"|[^)]*)\)\)\)', "", text
    )
    pos, _, init = extract_function(text, "init")
    _, args, body = extract_function(text, "exec")
    declarations = re.sub(r"/\*[\s\S]*?\*/|//[^\n]*", "", text[:pos]).strip()
    declarations = re.sub(r"(?:\binline\s*)+$", "", declarations).strip()
    if re.search(r"[^\w\s\[\];*]", declarations):
        raise Error("unsupported state declaration in " + name)
    fields = []
    for decl in declarations.split(";"):
        decl = decl.strip()
        if decl:
            match = re.search(r"([A-Za-z_]\w*)\s*(?:\[[^]]+\])?\s*$", decl)
            if not match:
                raise Error("unsupported state declaration: " + decl)
            fields.append(match.group(1))
    inputs = []
    outputs = []
    types = {}
    for arg in args.split(","):
        arg = arg.strip()
        if not arg:
            continue
        match = re.fullmatch(
            r"(in|out)\s+(?:(sample|control)\s+|const\s+char\s*\*\s*)([A-Za-z_]\w*)",
            arg,
        )
        if not match:
            raise Error(f"{name}: unsupported parameter {arg!r}")
        direction, kind, argname = match.groups()
        (inputs if direction == "in" else outputs).append(argname)
        if direction == "in":
            types[argname] = "double" if kind else "const char *"
    if len(inputs + outputs) != len(set(inputs + outputs)) or set(fields) & set(inputs):
        raise Error(name + ": use distinct names for inputs, outputs and internal state")
    if not outputs or any(o not in fields for o in outputs):
        raise Error(name + ": outputs must name state fields")
    declarations = re.sub(r"\bextern\s+", "", declarations)
    return dict(
        name=name,
        includes=includes,
        links=links,
        decls=declarations,
        fields=fields,
        inputs=inputs,
        input_types=types,
        outputs=outputs,
        init=qualify_state_fields(init, fields),
        body=qualify_state_fields(body, fields),
    )


# Numeric conversion needs a separate scanner that preserves entire literals.
C_TOKENS = re.compile(
    r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|\b(?:\d+\.\d*|\.\d+|\d+[eE][+-]?\d+)(?:[eE][+-]?\d+)?[fFlL]?\b|\b[A-Za-z_]\w*\b|.)',
    re.S,
)
FLOAT_FUNCTIONS = {
    x: x + "f"
    for x in (
        "sin",
        "cos",
        "tan",
        "pow",
        "exp",
        "log",
        "sqrt",
        "floor",
        "ceil",
        "fabs",
        "fmod",
        "modf",
        "tanh",
        "sinh",
        "cosh",
    )
}


def single_precision_c(source):
    out = []
    for token in C_TOKENS.findall(source):
        if token == "double":
            token = "float"
        elif token in FLOAT_FUNCTIONS:
            token = FLOAT_FUNCTIONS[token]
        elif token == "M_PI":
            token = "3.14159265358979323846f"
        elif re.fullmatch(
            r"(?:\d+\.\d*|\.\d+|\d+[eE][+-]?\d+)(?:[eE][+-]?\d+)?", token
        ):
            token += "f"
        out.append(token)
    return "".join(out)


def compile_patch(source, *, effect=False):
    """Compile patch text into C source and a JSON-compatible description."""
    title, controls, nodes, output = parse_patch(source, effect=effect)
    specs = {spec["name"]: spec for spec, inputs in nodes}
    includes = sorted(
        {header for spec in specs.values() for header in spec["includes"]}
    )
    links = sorted({link for spec in specs.values() for link in spec["links"]})
    metadata = dict(title=title, controls=controls, links=links, modules=list(specs))
    return generate_c(specs, includes, nodes, output), metadata


def literal(node):
    try:
        value = ast.literal_eval(node)
    except (ValueError, TypeError):
        raise Error("expected a literal value")
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise Error("unsupported literal")
    return value


def parse_control(call):
    if len(call.args) != 1 or not isinstance(literal(call.args[0]), str):
        raise Error("knob requires a label")
    if any(k.arg is None for k in call.keywords):
        raise Error("keyword expansion not allowed")
    options = {k.arg: literal(k.value) for k in call.keywords}
    if (
        len(options) != len(call.keywords)
        or not {"default", "minimum", "maximum"} <= set(options)
        or set(options) - {"default", "minimum", "maximum", "down", "up"}
        or (("down" in options) != ("up" in options))
    ):
        raise Error(
            "control needs default, minimum and maximum; optional legacy down/up must be paired"
        )
    minimum, maximum, default = (
        options["minimum"],
        options["maximum"],
        options["default"],
    )
    if (
        not all(
            isinstance(x, (float, int)) and math.isfinite(x)
            for x in (minimum, maximum, default)
        )
        or not minimum < maximum
        or not minimum <= default <= maximum
    ):
        raise Error("invalid knob range/default")
    if "down" in options:
        for key in (options["down"], options["up"]):
            if (
                not isinstance(key, str)
                or len(key) != 1
                or not key.isascii()
                or not key.isprintable()
            ):
                raise Error(f"invalid legacy key {key!r}")
    label = literal(call.args[0])
    if (
        not label
        or len(label) > 64
        or not label.isascii()
        or any(ord(c) < 32 for c in label)
    ):
        raise Error("label must be 1–64 printable ASCII characters")
    return dict(label=label, **options)


def parse_patch(source, *, effect=False):
    """Resolve connections in source order so inputs refer to earlier nodes."""
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        raise Error(f"line {e.lineno}: {e.msg}") from e
    controls = []
    signals = {"input": ("buffer[2*i]", False)} if effect else {}
    named_outputs = {}
    nodes = []
    title = "Moodler"
    output = None

    # A signal is (C expression, stable for this render block). Module
    # outputs can change every sample. Pitch, gate and knobs cannot.
    def resolve_signal(node_expr):
        if isinstance(node_expr, ast.BinOp):
            op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}.get(type(node_expr.op))
            if not op:
                raise Error("signal arithmetic supports +, - and *")
            left, fixed_left = resolve_signal(node_expr.left)
            right, fixed_right = resolve_signal(node_expr.right)
            return f"({left} {op} {right})", fixed_left and fixed_right
        if isinstance(node_expr, ast.Call) and isinstance(node_expr.func, ast.Name) and node_expr.func.id == "transpose":
            if len(node_expr.args) != 2 or node_expr.keywords:
                raise Error("expected transpose(pitch, semitones)")
            base, fixed_base = resolve_signal(node_expr.args[0])
            steps, fixed_steps = resolve_signal(node_expr.args[1])
            return f"({base} + ({steps}) / 120.0)", fixed_base and fixed_steps
        if isinstance(node_expr, (ast.Constant, ast.UnaryOp)):
            value = literal(node_expr)
            if not isinstance(value, (int, float)):
                raise Error("signal constants must be numeric")
            if not math.isfinite(value):
                raise Error("constant must be finite")
            return repr(float(value)), True
        if isinstance(node_expr, ast.Attribute) and isinstance(
            node_expr.value, ast.Name
        ):
            node = node_expr.value.id
            if node not in named_outputs or node_expr.attr not in named_outputs[node]:
                raise Error("unknown module output " + node + "." + node_expr.attr)
            return named_outputs[node][node_expr.attr], False
        if isinstance(node_expr, ast.Name):
            if node_expr.id in named_outputs:
                raise Error("select a named output, e.g. " + node_expr.id + ".result")
            if effect and node_expr.id in ("pitch", "gate"):
                raise Error("Effects use input instead of pitch and gate")
            if node_expr.id in ("pitch", "gate"):
                return node_expr.id, True
            if node_expr.id in signals:
                return signals[node_expr.id]
            raise Error("unknown or forward signal " + node_expr.id)
        raise Error("inputs must be numbers or named signals")

    for statement in tree.body:
        if (
            isinstance(statement, ast.Expr)
            and isinstance(statement.value, ast.Call)
            and isinstance(statement.value.func, ast.Name)
        ):
            directive = statement.value
            if (
                directive.func.id == "title"
                and len(directive.args) == 1
                and not directive.keywords
                and isinstance(literal(directive.args[0]), str)
            ):
                title = literal(directive.args[0])
                if (
                    not title
                    or len(title) > 64
                    or not title.isascii()
                    or any(ord(ch) < 32 for ch in title)
                ):
                    raise Error("title must be 1–64 printable ASCII characters")
                continue
            if (
                directive.func.id == "output"
                and len(directive.args) == 1
                and not directive.keywords
            ):
                if output is not None:
                    raise Error("output specified twice")
                output = resolve_signal(directive.args[0])
                continue
            raise Error("expected title(...) or output(signal)")
        if (
            not isinstance(statement, ast.Assign)
            or len(statement.targets) != 1
            or not isinstance(statement.targets[0], ast.Name)
            or not isinstance(statement.value, ast.Call)
            or not isinstance(statement.value.func, ast.Name)
        ):
            raise Error("expected name = module(...)")
        name = statement.targets[0].id
        call = statement.value
        module = call.func.id
        if name in signals or name in named_outputs or name in ("pitch", "gate"):
            raise Error("duplicate or reserved signal " + name)
        if module in ("control", "knob"):
            controls.append(parse_control(call))
            signals[name] = (f"controls[{len(controls) - 1}]", True)
            continue
        if module not in SUPPORTED:
            raise Error(
                f"unsupported module {module}; supported: {', '.join(sorted(SUPPORTED))}"
            )
        if call.args or any(k.arg is None for k in call.keywords):
            raise Error(module + ": use named inputs")
        spec = read_template(module)
        inputs = {}
        for k in call.keywords:
            if k.arg in inputs:
                raise Error("duplicate input " + k.arg)
            if spec["input_types"].get(k.arg) == "const char *":
                pattern = literal(k.value)
                if (
                    not isinstance(pattern, str)
                    or not pattern
                    or len(pattern) > 64
                    or any(symbol not in "abcdefg." for symbol in pattern)
                ):
                    raise Error("pattern must contain 1–64 characters from a–g and .")
                inputs[k.arg] = (json.dumps(pattern), True)
            else:
                inputs[k.arg] = resolve_signal(k.value)
        if len(inputs) != len(call.keywords) or set(inputs) != set(spec["inputs"]):
            raise Error(f"{module} inputs must be: " + ", ".join(spec["inputs"]))
        index = len(nodes)
        nodes.append((spec, inputs))
        if len(spec["outputs"]) == 1:
            signals[name] = (f"n{index}.{spec['outputs'][0]}", False)
        else:
            named_outputs[name] = {out: f"n{index}.{out}" for out in spec["outputs"]}
    if output is None:
        raise Error("missing output(signal)")
    return title, controls, nodes, output


def emit_module(lines, name, spec):
    extra = (
        " double cached_pitch; double cached_frequency; int pitch_ready;"
        if name == "audio_sin"
        else ""
    )
    lines.append(f"struct mod_{name} {{ {spec['decls']}{extra} }};")
    extra_init = "s->pitch_ready = 0;" if name == "audio_sin" else ""
    init_body = spec["init"]
    if name == "vca":
        init_body = re.sub(r"printf\([^;]*\);", "", init_body)
    lines.append(
        f"static void init_{name}(struct mod_{name} *s) {{ {init_body} {extra_init} }}"
    )
    body = re.sub(r"if\s*\(0\)\s*printf\([^;]*\);", "", spec["body"])
    args = spec["inputs"][:]
    if name == "sequencer":
        body = re.sub(r"printf\([^;]*\);", "", body)
    # Avoid recalculating oscillator frequency for a steady pitch.
    if name == "audio_sin":
        body = body.replace(
            "double frequency = signal_to_frequency(freq);",
            "if (!s->pitch_ready || freq != s->cached_pitch) { "
            "s->cached_pitch=freq; "
            "s->cached_frequency=signal_to_frequency(freq); "
            "s->pitch_ready=1; } "
            "double frequency=s->cached_frequency;",
        )
    if name == "clock":
        body = body.replace(
            "s->phase += 2*M_PI*rate*dt;",
            "s->phase += 2*M_PI*rate*dt; if (s->phase >= 2*M_PI) s->phase -= 2*M_PI;",
        )
    # The render function supplies precomputed envelope rates.
    if name == "adsr":
        body = re.sub(
            r'printf\("Unknown ADSR state: %d\\n",\s*s->state\);', "(void)0;", body
        )
        body = body.replace("exp(-s->decay_rate)", "decay_factor").replace(
            "exp(-s->release_rate)", "release_factor"
        )
        for param in ("attack", "decay", "release"):
            body = body.replace(f"{param} ? dt/{param} : 0.0", f"{param}_rate_value")
        args += [
            "attack_rate_value",
            "decay_rate_value",
            "release_rate_value",
            "decay_factor",
            "release_factor",
        ]
    lines.append(
        f"static inline void run_{name}(struct mod_{name} *s"
        + "".join(", " + spec["input_types"].get(x, "double") + " " + x for x in args)
        + ") {"
        + body
        + "}"
    )


def render_arguments(lines, index, spec, inputs):
    # Hoist only block-stable ADSR calculations outside the sample loop.
    args = [inputs[k][0] for k in spec["inputs"]]
    if spec["name"] == "adsr":
        rates = {}
        for attr in ("attack", "decay", "release"):
            expression, block_stable = inputs[attr]
            rate = f"(({expression}) != 0 ? dt/({expression}) : 0.0)"
            if block_stable:
                lines.append(f"const double rate_{attr}{index} = {rate};")
                rate = f"rate_{attr}{index}"
            rates[attr] = rate
            args.append(rate)
        for attr in ("decay", "release"):
            expression, block_stable = inputs[attr]
            factor = f"exp(-({rates[attr]}))"
            if block_stable:
                lines.append(f"const double factor_{attr}{index} = {factor};")
                factor = f"factor_{attr}{index}"
            args.append(factor)
    return args


def generate_c(specs, includes, nodes, output):
    """Emit module definitions, patch initialization and the audio render loop."""
    lines = ["#include <math.h>", "#include <stdio.h>", '#include "moodler_lib.h"'] + [
        '#include "' + x + '"' for x in includes
    ]
    lines += ["const double dt = 1.0 / 48000.0;"]
    # Emit each module type once, then allocate state for each instance.
    for name, spec in specs.items():
        emit_module(lines, name, spec)
    for i, (spec, _) in enumerate(nodes):
        lines.append(f"static struct mod_{spec['name']} n{i};")
    lines.append("void patch_init(void) {")
    for i, (spec, _) in enumerate(nodes):
        lines.append(f"init_{spec['name']}(&n{i});")
    lines.append("}")
    lines.append(
        "void patch_render(double pitch, double gate, const double *controls, double *buffer, int frames) {"
    )
    args_by_node = [
        render_arguments(lines, i, spec, inputs)
        for i, (spec, inputs) in enumerate(nodes)
    ]
    lines.append("for (int i=0; i<frames; ++i) {")
    for i, ((spec, _), args) in enumerate(zip(nodes, args_by_node)):
        lines.append(
            f"run_{spec['name']}(&n{i}" + "".join(", " + a for a in args) + ");"
        )
    lines.append(f"buffer[2*i] = buffer[2*i+1] = {output[0]};")
    lines += ["}", "}"]
    return re.sub(
        r"(?<![\w.])(\d+\.)(?![\w\d])",
        r"\1f",
        single_precision_c("\n".join(lines) + "\n"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patch", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "generated")
    args = parser.parse_args()
    try:
        code, metadata = compile_patch(args.patch.read_text())
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / "patch.c").write_text(code)
        (args.output / "patch.json").write_text(json.dumps(metadata, indent=2) + "\n")
        print(f"Generated {args.output / 'patch.c'} and patch.json")
    except (Error, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
