"""Compile musical rules with finite choices into transition choices."""
import ast
from collections import Counter
from functools import wraps
import inspect
from textwrap import dedent


class _Rules(ast.NodeTransformer):
    def visit_Assert(self, node):
        # Rejection, not a Python assertion: works under python -O too.
        return ast.copy_location(ast.If(ast.UnaryOp(ast.Not(), node.test),
                                        [ast.Return(None)], []), node)


def _names(node, context):
    return {x.id for x in ast.walk(node)
            if isinstance(x, ast.Name) and isinstance(x.ctx, context)}


def _live(body, live):
    """Conservative backwards liveness across a deterministic block."""
    for stmt in reversed(body):
        if isinstance(stmt, ast.Assign):
            for target in stmt.targets:
                live -= _names(target, ast.Store)
        elif isinstance(stmt, ast.AugAssign):
            live |= _names(stmt.target, ast.Store)
        live |= _names(stmt, ast.Load)
    return live


def music_rule(fn):
    """Declare a musical rule with finite choices and assertions.

    Write ``note = choose(options)`` as a top-level assignment and return
    ``(next_state, event)``. Assertions reject choices that break the rule.
    """
    lines, start = inspect.getsourcelines(fn)
    tree = ast.parse(dedent(''.join(lines)))
    ast.increment_lineno(tree, start-1)
    rule = tree.body[0]
    args = rule.args
    if (fn.__closure__ or args.vararg or args.kwarg or args.kwonlyargs or args.defaults
            or not isinstance(rule.body[-1], ast.Return)):
        raise TypeError("Use positional parameters, no captures and one final return")

    # Each cut's input consists of the live prefix values and one new choice.
    parameters = [a.arg for a in args.posonlyargs+args.args]
    available = set(parameters)
    blocks = [[]]
    cuts = []
    choices = set()
    for stmt in rule.body:
        if (isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call)
                and isinstance(stmt.value.func, ast.Name) and stmt.value.func.id == "choose"):
            call = stmt.value
            if (len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name)
                    or len(call.args) != 1 or call.keywords):
                raise TypeError("Expected name = choose(finite_domain)")
            choices.add(call.func)
            cuts.append((stmt.targets[0].id, call.args[0], available.copy()))
            blocks.append([])
        else:
            blocks[-1].append(stmt)
        available |= _names(stmt, ast.Store)
    for node in ast.walk(rule):
        if isinstance(node, ast.Name) and node.id == "choose" and node not in choices:
            raise TypeError("choose must be a top-level assignment")
        if ((isinstance(node, ast.Return) and node is not rule.body[-1])
                or isinstance(node, (ast.Yield, ast.YieldFrom, ast.NamedExpr, ast.Delete,
                                     ast.Global, ast.Nonlocal, ast.Lambda, ast.Try))
                or (isinstance(node, ast.FunctionDef) and node is not rule)):
            raise TypeError(f"Unsupported in a music rule: {type(node).__name__}")

    inputs = [parameters]
    live = set()
    for i in range(len(cuts), 0, -1):
        name, domain, available = cuts[i-1]
        live = (_live(blocks[i], live) & available) - {name}
        inputs.insert(1, sorted(live)+[name])
        live |= _names(domain, ast.Load)

    stages = []
    for i, body in enumerate(blocks):
        if i < len(cuts):
            carry = [ast.Name(x, ast.Load()) for x in inputs[i+1][:-1]]
            body.append(ast.Return(ast.Tuple([ast.Tuple(carry, ast.Load()), cuts[i][1]], ast.Load())))
        stage = ast.parse("def stage(): pass")
        stage.body[0].args.args = [ast.arg(arg=x) for x in inputs[i]]
        stage.body[0].body = body
        code = compile(ast.fix_missing_locations(_Rules().visit(stage)), fn.__code__.co_filename, "exec")
        namespace = {}
        exec(code, fn.__globals__, namespace)
        stages.append(namespace["stage"])

    def expand(frontier):
        for (carry, domain), count in frontier.items():
            for value in domain:
                yield carry+(value,), count

    @wraps(fn)
    def transitions(*values):
        paths = [(values, 1)]
        for stage in stages[:-1]:
            following = Counter()
            for key, count in paths:
                result = stage(*key)
                if result is not None:
                    carry, domain = result
                    following[carry, tuple(domain)] += count
            paths = expand(following)
        outputs = Counter()
        for key, count in paths:
            result = stages[-1](*key)
            if result is not None:
                outputs[result] += count
        return outputs

    return transitions
