import ast
import re

def analyze_python(code):
    issues = []
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        issues.append({
            "severity": "Error",
            "line": exc.lineno or 1,
            "message": exc.msg or "Syntax error",
            "suggestion": "Check brackets, colons, indentation and spelling near this line."
        })
        return issues

    defined = set()
    used = set()
    builtins = set(dir(__builtins__))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(node.name)
        elif isinstance(node, ast.Name):
            if isinstance(node.ctx, (ast.Store, ast.Param)):
                defined.add(node.id)
            elif isinstance(node.ctx, ast.Load):
                used.add(node.id)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                defined.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                defined.add(alias.asname or alias.name)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id not in defined and node.func.id not in builtins:
                issues.append({
                    "severity": "Warning", "line": getattr(node, "lineno", 1),
                    "message": f"'{node.func.id}' may be undefined.",
                    "suggestion": "Check the function name or define/import it before calling."
                })
        if isinstance(node, ast.Compare):
            for op in node.ops:
                if isinstance(op, ast.Eq) and isinstance(node.left, ast.Constant) and node.left.value is None:
                    issues.append({
                        "severity": "Suggestion", "line": getattr(node, "lineno", 1),
                        "message": "Use 'is None' instead of '== None'.",
                        "suggestion": "Replace == None with is None."
                    })
                    break

    # Simple style checks
    for number, line in enumerate(code.splitlines(), 1):
        if len(line) > 100:
            issues.append({
                "severity": "Suggestion", "line": number,
                "message": "Line is longer than 100 characters.",
                "suggestion": "Consider splitting this line for readability."
            })
        if line.rstrip() != line:
            issues.append({
                "severity": "Suggestion", "line": number,
                "message": "Trailing whitespace detected.",
                "suggestion": "Remove spaces or tabs at the end of this line."
            })
    return issues

def analyze_generic(code, language):
    issues = []
    patterns = [
        (r'==\s*[^=]', "Possible assignment/comparison confusion; verify the operator.", "Suggestion"),
        (r'\bTODO\b|\bFIXME\b', "TODO/FIXME marker found; check whether unfinished work remains.", "Suggestion"),
    ]
    for pattern, message, severity in patterns:
        for match in re.finditer(pattern, code):
            line = code.count("\n", 0, match.start()) + 1
            issues.append({"severity": severity, "line": line, "message": message,
                           "suggestion": "Review this line and confirm it matches your intention."})
    opens = {"(": ")", "[": "]", "{": "}"}
    stack = []
    quote = None
    escaped = False
    line = 1
    for ch in code:
        if ch == "\n":
            line += 1
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
            continue
        if ch in ("'", '"', "`"):
            quote = ch
        elif ch in opens:
            stack.append((ch, line))
        elif ch in opens.values():
            if not stack or opens[stack[-1][0]] != ch:
                issues.append({"severity": "Warning", "line": line,
                               "message": f"Unexpected closing bracket '{ch}'.",
                               "suggestion": "Match opening and closing brackets."})
                break
            stack.pop()
    for bracket, at_line in stack:
        issues.append({"severity": "Warning", "line": at_line,
                       "message": f"Opening bracket '{bracket}' is not closed.",
                       "suggestion": f"Add the matching '{opens[bracket]}'."})
    return issues

def analyze_code(code, language):
    language = (language or "python").lower()
    if language == "python":
        issues = analyze_python(code)
    else:
        issues = analyze_generic(code, language)
    errors = sum(x["severity"] == "Error" for x in issues)
    warnings = sum(x["severity"] == "Warning" for x in issues)
    score = max(0, 100 - errors * 25 - warnings * 10 - (len(issues) - errors - warnings) * 3)
    return {"issues": issues, "score": score, "summary": {
        "errors": errors, "warnings": warnings,
        "suggestions": len(issues) - errors - warnings
    }}
