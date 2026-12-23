"""Run selected repository JASS routines with fake native bindings, not the game engine."""
import ast
from pathlib import Path
import re


def run_functions(namespace, routines):
    """Translate only the limited scalar subset present in selected routines."""
    routines = list(routines)
    story_index = "WC3Poc_StoryResultIndex"
    # Focused tests use the same pure index mapping as the packed script.
    if (not any(name == story_index for _, name in routines)
            and story_index not in namespace
            and any(story_index in source.read_text() for source, _ in routines)):
        routines.insert(0, (Path(__file__).resolve().parents[1] / "src/ports.j", story_index))
    payload = []
    for source, name in routines:
        definition = re.search(
            rf"^function {re.escape(name)} takes (.*?) returns \w+\n(.*?)^endfunction$",
            source.read_text(), re.MULTILINE | re.DOTALL,
        )
        if not definition:
            raise ValueError(f"missing function {name}")
        args, content = definition.groups()
        names = "" if args == "nothing" else ", ".join(pair.split()[1] for pair in args.split(", "))
        payload.append(f"def {name}({names}):")
        scalars = set(re.findall(r"^\s*set (\w+)\s*=", content, re.MULTILINE))
        locals_ = set(re.findall(r"^\s*local \w+ (\w+)", content, re.MULTILINE))
        globals_ = sorted(scalars - locals_ - set(names.split(", ")))
        if any(name not in namespace for name in globals_):
            raise ValueError(f"unbound JASS scalar assignment in {name}: {globals_}")
        if globals_:
            payload.append("    global " + ", ".join(globals_))
        depth = 1
        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            if line.startswith("local "):
                data = re.fullmatch(r"local (integer|boolean|unit|item|real|string|player|dialog|button|group|framehandle|texttag) (\w+)(?: = (.+))?", line)
                if not data:
                    raise ValueError(line)
                defaults = {"integer": "0", "boolean": "False", "unit": "None", "item": "None", "player": "None", "dialog": "None", "button": "None", "group": "None", "framehandle": "None", "texttag": "None", "real": "0.0", "string": "''"}
                line = f"{data[2]} = {data[3] or defaults[data[1]]}"
            elif line.startswith(("set ", "call ")):
                line = line.split(" ", 1)[1]
            elif line == "loop":
                payload.append("    " * depth + "while True:")
                depth += 1
                continue
            elif line.startswith("exitwhen "):
                payload.append("    " * depth + f"if {line[9:]}: break")
                continue
            elif line in ("endif", "endloop"):
                depth -= 1
                continue
            elif line == "else":
                payload.append("    " * (depth - 1) + "else:")
                continue
            elif line.startswith(("if ", "elseif ")):
                if not line.endswith(" then"):
                    raise ValueError(line)
                if line.startswith("elseif "):
                    depth -= 1
                    line = "elif " + line[7:]
                payload.append("    " * depth + line[:-5] + ":")
                depth += 1
                continue
            elif line != "return" and not line.startswith("return "):
                raise ValueError(line)
            payload.append("    " * depth + line)
        if depth != 1:
            raise ValueError("unbalanced control flow")

    parsed = ast.parse("\n".join(payload))
    allowed = (
        ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Assign, ast.Return, ast.Global,
        ast.Subscript, ast.If, ast.While, ast.Break, ast.Expr, ast.Name, ast.Load,
        ast.Store, ast.Constant, ast.BinOp, ast.UnaryOp, ast.UAdd, ast.USub,
        ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Compare, ast.Eq, ast.NotEq,
        ast.Gt, ast.GtE, ast.Lt, ast.LtE, ast.BoolOp, ast.And, ast.Or, ast.Not,
        ast.Call,
    )
    for node in ast.walk(parsed):
        if not isinstance(node, allowed) or (isinstance(node, ast.Name) and node.id.startswith("_")):
            raise ValueError(f"unsupported JASS test node: {ast.dump(node)}")
        if isinstance(node, ast.Call) and (not isinstance(node.func, ast.Name)
                                          or node.func.id not in namespace
                                          and node.func.id not in {name for _, name in routines}):
            raise ValueError(f"unexpected test binding: {ast.dump(node.func)}")
    class NumericDivision(ast.NodeTransformer):
        def visit_BinOp(self, node):
            node = self.generic_visit(node)
            if isinstance(node.op, ast.Div):
                return ast.copy_location(ast.Call(ast.Name("test_jass_div", ast.Load()),
                                                 [node.left, node.right], []), node)
            return node

    def jdiv(a, b):
        if isinstance(a, float) or isinstance(b, float):
            return a / b
        return (abs(a) // abs(b)) * (-1 if (a < 0) != (b < 0) else 1)

    namespace.update(__builtins__={}, test_jass_div=jdiv, false=False, true=True, null=None)
    exec(compile(ast.fix_missing_locations(NumericDivision().visit(parsed)), "<selected-jass>", "exec"), namespace)
    return namespace
