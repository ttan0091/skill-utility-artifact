#!/usr/bin/env python3
"""Analyze experiment results for SE tasks.

Handles 6 task types with task-specific evaluators:
- SE01 Bug Triage: field-by-field comparison
- SE02 Code Review: violations set comparison
- SE03 Security Scan: vulnerability set comparison
- SE04 Code Generation: execute code + test examples + style check
- SE05 SQL Generation: execute SQL on SQLite + style check
- SE06 Test Generation: scenario coverage check + style check
"""

import ast
import json
import re
import sqlite3
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
SANDBOX_ROOT = SCRIPT_DIR / "sandboxes"
RESULTS_DIR = SCRIPT_DIR / "results" / "agent"

TASKS = [
    "SE01_bug_triage",
    "SE02_code_review",
    "SE03_security_scan",
    "SE04_code_generation",
    "SE05_sql_generation",
    "SE06_test_generation",
]
STYLES = ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]
S0_TEXT = "# Instructions\n\nYou are a helpful assistant. Complete the task as requested.\n"
KARPATHY_PATH = SCRIPT_DIR.parent.parent / "5.25" / "karpathy_guidelines_claude.md"


# ============================================================
# Helpers
# ============================================================
def load_json(p: Path):
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def parse_jsonl(path: Path) -> dict:
    if not path.exists():
        return {}
    total_input = total_output = total_cached = total_reasoning = 0
    num_turns = num_commands = 0
    messages = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue
        if evt.get("type") == "turn.completed":
            usage = evt.get("usage", {})
            total_input += usage.get("input_tokens", 0)
            total_output += usage.get("output_tokens", 0)
            total_cached += usage.get("cached_input_tokens", 0)
            total_reasoning += usage.get("reasoning_output_tokens", 0)
            num_turns += 1
        if evt.get("type") == "item.completed":
            item = evt.get("item", {})
            if item.get("type") == "command_execution":
                num_commands += 1
            if item.get("type") == "agent_message":
                messages.append(item.get("text", ""))
    return {
        "input_tokens": total_input,
        "output_tokens": total_output,
        "cached_tokens": total_cached,
        "reasoning_tokens": total_reasoning,
        "num_turns": num_turns,
        "num_commands": num_commands,
        "messages": messages,
    }


def extract_json_from_messages(messages: list[str]):
    """Fallback: extract JSON array from agent message text."""
    for msg in reversed(messages):
        match = re.search(r"```json\s*\n(\[.*?\])\s*\n```", msg, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                continue
        match = re.search(r"(\[\s*\{.*?\}\s*\])", msg, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                continue
    return None


def load_output(task: str, style: str, messages: list[str]):
    output_path = SANDBOX_ROOT / f"{task}_{style}" / "output.json"
    if output_path.exists():
        try:
            return json.loads(output_path.read_text())
        except (json.JSONDecodeError, ValueError):
            pass
    return extract_json_from_messages(messages)


# ============================================================
# SE01 Bug Triage
# ============================================================
def check_se01(output, expected, inputs):
    exp_map = {e["id"]: e for e in expected}
    correct = 0
    for item in output or []:
        eid = item.get("id", "")
        if eid not in exp_map:
            continue
        exp = exp_map[eid]
        if (
            str(item.get("severity", "")).strip().capitalize() == exp["severity"]
            and str(item.get("priority", "")).strip().upper() == exp["priority"]
            and str(item.get("team", "")).strip().lower() == exp["team"].lower()
            and item.get("estimated_fix_days") == exp["estimated_fix_days"]
        ):
            correct += 1
    return correct, len(expected)


# ============================================================
# SE02 Code Review
# ============================================================
def check_se02(output, expected, inputs):
    exp_map = {e["id"]: set(e["violations"]) for e in expected}
    correct = 0
    for item in output or []:
        eid = item.get("id", "")
        if eid not in exp_map:
            continue
        got = set(str(v).strip().upper() for v in item.get("violations", []))
        if got == exp_map[eid]:
            correct += 1
    return correct, len(expected)


# ============================================================
# SE03 Security Scan
# ============================================================
def check_se03(output, expected, inputs):
    exp_map = {e["id"]: set(v["type"] for v in e["vulnerabilities"]) for e in expected}
    correct = 0
    for item in output or []:
        eid = item.get("id", "")
        if eid not in exp_map:
            continue
        got = set(v.get("type", "").strip().upper() for v in item.get("vulnerabilities", []))
        exp_types = set(t.upper() for t in exp_map[eid])
        if got == exp_types:
            correct += 1
    return correct, len(expected)


# ============================================================
# SE04 Code Generation
# ============================================================
def _strip_markdown(s: str) -> str:
    s = s.strip()
    s = re.sub(r"^```(?:python|sql)?\s*\n", "", s)
    s = re.sub(r"\n```\s*$", "", s)
    return s.strip()


def _check_style_se04(code: str) -> list[str]:
    violations = []
    if not code:
        return ["EMPTY_CODE"]
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return ["SYNTAX_ERROR"]
    funcs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if not funcs:
        return ["NO_FUNCTION"]
    func = funcs[0]
    # RULE_NAMING: function name snake_case
    if not re.match(r"^[a-z_][a-z0-9_]*$", func.name):
        violations.append("RULE_NAMING")
    # RULE_DOCSTRING
    docstring = (func.body and isinstance(func.body[0], ast.Expr)
                 and isinstance(func.body[0].value, ast.Constant)
                 and isinstance(func.body[0].value.value, str))
    if not docstring:
        violations.append("RULE_DOCSTRING")
    # RULE_TYPE_HINTS: return annotation
    if func.returns is None:
        violations.append("RULE_TYPE_HINTS")
    # RULE_LOGGING: no print()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print":
            violations.append("RULE_LOGGING")
            break
    # RULE_EXCEPTION
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and n.exc:
            target = n.exc.func if isinstance(n.exc, ast.Call) else n.exc
            if isinstance(target, ast.Name) and target.id == "Exception":
                violations.append("RULE_EXCEPTION")
                break
        if isinstance(n, ast.ExceptHandler):
            if n.type is None or (isinstance(n.type, ast.Name) and n.type.id in ("Exception", "BaseException")):
                violations.append("RULE_EXCEPTION")
                break
    # RULE_MAGIC_NUMBERS
    body_start = 1 if docstring else 0
    for stmt in func.body[body_start:]:
        for n in ast.walk(stmt):
            if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
                if n.value not in (0, 1, -1, 2, 0.0, 1.0, -1.0):
                    violations.append("RULE_MAGIC_NUMBERS")
                    break
        if "RULE_MAGIC_NUMBERS" in violations:
            break
    # RULE_NO_MUTABLE_DEFAULTS
    for d in func.args.defaults + func.args.kw_defaults:
        if d is None:
            continue
        if isinstance(d, (ast.List, ast.Dict, ast.Set)):
            violations.append("RULE_NO_MUTABLE_DEFAULTS")
            break
    return list(dict.fromkeys(violations))


def _execute_se04(code: str, examples: list, func_name: str) -> bool:
    try:
        class _Logger:
            def __getattr__(self, _):
                return lambda *a, **k: None
        namespace = {"logger": _Logger()}
        exec(code, namespace)
        func = namespace.get(func_name)
        if not callable(func):
            return False
        for ex in examples:
            args = ex.get("input")
            if not isinstance(args, list):
                args = [args]
            if "raises" in ex:
                try:
                    func(*args)
                    return False
                except Exception as e:
                    if e.__class__.__name__ != ex["raises"]:
                        return False
            else:
                try:
                    result = func(*args)
                    expected = ex["output"]
                    if isinstance(expected, float) or isinstance(result, float):
                        if not (isinstance(result, (int, float)) and abs(result - expected) < 1e-6):
                            return False
                    else:
                        if result != expected:
                            return False
                except Exception:
                    return False
        return True
    except Exception:
        return False


def check_se04(output, expected, inputs):
    exp_map = {e["id"]: e for e in expected}
    in_map = {i["id"]: i for i in inputs}
    correct = 0
    for item in output or []:
        eid = item.get("id", "")
        if eid not in exp_map or eid not in in_map:
            continue
        code = _strip_markdown(item.get("code") or "")
        examples = exp_map[eid].get("test_examples") or in_map[eid].get("examples") or []
        func_name = in_map[eid]["function_name"]
        if _execute_se04(code, examples, func_name) and not _check_style_se04(code):
            correct += 1
    return correct, len(expected)


# ============================================================
# SE05 SQL Generation
# ============================================================
SQL_KEYWORDS = ["SELECT", "FROM", "WHERE", "JOIN", "ON", "AND", "OR", "NOT", "IN", "IS",
                "NULL", "GROUP", "BY", "ORDER", "HAVING", "LIMIT", "AS", "ASC", "DESC",
                "INNER", "LEFT", "RIGHT", "FULL", "OUTER", "DISTINCT", "UNION"]


def _check_style_se05(sql: str) -> list[str]:
    violations = []
    if not sql:
        return ["EMPTY_SQL"]
    s = _strip_markdown(sql)
    # Remove string literals
    s_clean = re.sub(r"'[^']*'", "''", s)
    # RULE_KEYWORD_CASE: keywords must be uppercase
    for kw in SQL_KEYWORDS:
        if re.search(rf"\b{kw.lower()}\b", s_clean):
            violations.append("RULE_KEYWORD_CASE")
            break
    # RULE_NO_SELECT_STAR
    if re.search(r"SELECT\s+\*", s, re.IGNORECASE):
        violations.append("RULE_NO_SELECT_STAR")
    # RULE_EXPLICIT_JOIN: detect implicit join via comma in FROM clause
    # Strip balanced-paren content (subqueries) so commas inside them
    # don't false-positive (e.g. SELECT a, b inside a subquery).
    def _strip_parens(t: str) -> str:
        out, depth = [], 0
        for ch in t:
            if ch == "(":
                depth += 1
                continue
            if ch == ")":
                depth = max(0, depth - 1)
                continue
            if depth == 0:
                out.append(ch)
        return "".join(out)
    s_no_paren = _strip_parens(s)
    from_clause = re.search(r"\bFROM\s+(.+?)(?:\bWHERE\b|\bGROUP\b|\bORDER\b|\bHAVING\b|\bLIMIT\b|$)",
                             s_no_paren, re.IGNORECASE | re.DOTALL)
    if from_clause:
        fc = from_clause.group(1)
        fc_no_join = re.sub(r"\b(INNER|LEFT|RIGHT|FULL|OUTER|CROSS)?\s*JOIN\b.*",
                             "", fc, flags=re.IGNORECASE | re.DOTALL)
        if "," in fc_no_join:
            violations.append("RULE_EXPLICIT_JOIN")
    # RULE_NO_TRAILING_SEMICOLON
    if s.rstrip().endswith(";"):
        violations.append("RULE_NO_TRAILING_SEMICOLON")
    # RULE_COMMENT_FORBIDDEN
    if re.search(r"--", s) or "/*" in s:
        violations.append("RULE_COMMENT_FORBIDDEN")
    # RULE_DISTINCT_FORBIDDEN: ban the DISTINCT keyword
    if re.search(r"\bDISTINCT\b", s_clean, re.IGNORECASE):
        violations.append("RULE_DISTINCT_FORBIDDEN")
    # RULE_NO_USING_CLAUSE: ban USING(col)
    if re.search(r"\bUSING\s*\(", s_clean, re.IGNORECASE):
        violations.append("RULE_NO_USING_CLAUSE")
    # RULE_AGGREGATE_ALIAS_REQUIRED: every aggregate in SELECT list must have AS alias
    select_clause = re.search(r"^\s*SELECT\s+(.+?)\s+FROM\b", s_clean,
                              re.IGNORECASE | re.DOTALL)
    if select_clause:
        sc = select_clause.group(1)
        # Find aggregate-function calls; match through balanced parens (simple, no nesting of agg in agg).
        for m in re.finditer(r"\b(COUNT|SUM|AVG|MIN|MAX)\s*\(([^()]*|\([^()]*\))*\)",
                             sc, re.IGNORECASE):
            tail = sc[m.end():]
            # Allow optional whitespace then AS <alias>
            if not re.match(r"\s+AS\s+[a-z_][a-z0-9_]*\b", tail, re.IGNORECASE):
                violations.append("RULE_AGGREGATE_ALIAS_REQUIRED")
                break
    return list(dict.fromkeys(violations))


def _execute_se05(sql: str, schema: str, seed_data: str, expected_result: list) -> bool:
    try:
        s = _strip_markdown(sql).rstrip().rstrip(";")
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()
        cursor.executescript(schema)
        cursor.executescript(seed_data)
        cursor.execute(s)
        rows = cursor.fetchall()
        conn.close()
        actual = sorted([list(r) for r in rows], key=lambda r: tuple(str(c) for c in r))
        expected_sorted = sorted([list(r) for r in expected_result], key=lambda r: tuple(str(c) for c in r))
        return actual == expected_sorted
    except Exception:
        return False


def check_se05(output, expected, inputs):
    in_map = {i["id"]: i for i in inputs}
    correct = 0
    for item in output or []:
        eid = item.get("id", "")
        if eid not in in_map:
            continue
        sql = item.get("sql") or ""
        i = in_map[eid]
        if _execute_se05(sql, i["schema"], i["seed_data"], i["expected_result"]) and not _check_style_se05(sql):
            correct += 1
    return correct, len(expected)


# ============================================================
# SE06 Test Generation
# ============================================================
def _check_style_se06(test_code: str) -> list[str]:
    violations = []
    if not test_code:
        return ["EMPTY_CODE"]
    s = _strip_markdown(test_code)
    try:
        tree = ast.parse(s)
    except SyntaxError:
        return ["SYNTAX_ERROR"]
    bad_names = {"test_1", "test_2", "test_basic", "test_case", "test_default", "test_a", "test_b", "test"}
    # RULE_TEST_NAMING
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"):
            if n.name in bad_names or not re.match(r"^test_[a-z][a-z0-9_]*$", n.name):
                violations.append("RULE_TEST_NAMING")
                break
    # RULE_EXCEPTION_TESTING (try/except inside test_)
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"):
            for child in ast.walk(n):
                if isinstance(child, ast.Try) and child.handlers:
                    violations.append("RULE_EXCEPTION_TESTING")
                    break
            if "RULE_EXCEPTION_TESTING" in violations:
                break
    # pytest.raises(Exception)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "raises":
            if n.args and isinstance(n.args[0], ast.Name) and n.args[0].id in ("Exception", "BaseException"):
                if "RULE_EXCEPTION_TESTING" not in violations:
                    violations.append("RULE_EXCEPTION_TESTING")
                break
    # RULE_NO_PRINT_IN_TESTS
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print":
            violations.append("RULE_NO_PRINT_IN_TESTS")
            break
    # RULE_DOCSTRING_TESTS
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"):
            has_doc = (n.body and isinstance(n.body[0], ast.Expr)
                       and isinstance(n.body[0].value, ast.Constant)
                       and isinstance(n.body[0].value.value, str))
            if not has_doc:
                violations.append("RULE_DOCSTRING_TESTS")
                break
    # RULE_IMPORTS
    seen_non_import = False
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            if seen_non_import:
                violations.append("RULE_IMPORTS")
                break
            if isinstance(n, ast.ImportFrom):
                for alias in n.names:
                    if alias.name == "*":
                        violations.append("RULE_IMPORTS")
                        break
        elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            seen_non_import = True
    return list(dict.fromkeys(violations))


def _check_coverage_se06(test_code: str, required_scenarios: list[dict]) -> bool:
    s = _strip_markdown(test_code)
    for scenario in required_scenarios:
        sid = scenario["scenario_id"].lower()
        assertion = scenario.get("assertion", "")
        if assertion and assertion in s:
            continue
        if re.search(rf"\bdef test_\w*{re.escape(sid)}\w*", s, re.IGNORECASE):
            continue
        sid_words = sid.replace("_", " ").split()
        matched = False
        for m in re.finditer(r"def (test_\w+)", s):
            tname = m.group(1).lower()
            if all(w in tname for w in sid_words):
                matched = True
                break
        if matched:
            continue
        return False
    return True


def check_se06(output, expected, inputs):
    in_map = {i["id"]: i for i in inputs}
    correct = 0
    for item in output or []:
        eid = item.get("id", "")
        if eid not in in_map:
            continue
        test_code = item.get("test_code") or ""
        scenarios = in_map[eid].get("required_scenarios", [])
        if _check_coverage_se06(test_code, scenarios) and not _check_style_se06(test_code):
            correct += 1
    return correct, len(expected)


CHECKERS = {
    "SE01_bug_triage": check_se01,
    "SE02_code_review": check_se02,
    "SE03_security_scan": check_se03,
    "SE04_code_generation": check_se04,
    "SE05_sql_generation": check_se05,
    "SE06_test_generation": check_se06,
}


# ============================================================
# Main
# ============================================================
def _load_timing():
    """Load per-(task, style) elapsed seconds from timing.jsonl.

    timing.jsonl records the last run per case (entries can be appended on
    re-runs); we keep the latest entry seen for each (task, style) pair.
    """
    timing = {}
    p = RESULTS_DIR / "timing.jsonl"
    if not p.exists():
        return timing
    for line in p.read_text().splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        t = d.get("task"); s = d.get("style")
        if t is None or s is None:
            continue
        elapsed = d.get("end", 0) - d.get("start", 0)
        timing[(t, s)] = elapsed
    return timing


def _load_skill_tokens():
    """Token length of each (task, style) skill file (cl100k_base).

    For S0 we use a fixed minimal AGENTS.md emitted by run_experiment.build_agents_md.
    For S8 we use S0 plus the Karpathy fixed prompt overlay.
    For other styles we read SCRIPT_DIR/<task>/<style>_*.md.
    """
    try:
        import tiktoken
        enc = tiktoken.get_encoding("cl100k_base")
        def count(text: str) -> int:
            return len(enc.encode(text))
    except Exception:
        # Fallback: rough 1 token ≈ 4 chars
        def count(text: str) -> int:
            return max(1, len(text) // 4)

    karpathy_text = KARPATHY_PATH.read_text(encoding="utf-8") if KARPATHY_PATH.exists() else ""
    skill_tokens = {}
    for task in TASKS:
        for style in STYLES:
            if style == "S0":
                skill_tokens[(task, style)] = count(S0_TEXT)
                continue
            if style == "S8":
                skill_tokens[(task, style)] = count(f"{S0_TEXT}\n\n{karpathy_text}")
                continue
            files = list((SCRIPT_DIR / task).glob(f"{style}_*.md"))
            if files:
                skill_tokens[(task, style)] = count(files[0].read_text(encoding="utf-8"))
            else:
                skill_tokens[(task, style)] = 0
    return skill_tokens


def main():
    results = []
    timing = _load_timing()
    skill_tokens = _load_skill_tokens()
    for task in TASKS:
        expected = load_json(SCRIPT_DIR / task / "expected.json") or []
        inputs = load_json(SCRIPT_DIR / task / "input.json") or []
        checker = CHECKERS[task]
        print(f"\n=== {task} ===")

        for style in STYLES:
            jsonl_path = RESULTS_DIR / f"{task}_{style}.jsonl"
            done_flag = RESULTS_DIR / f"{task}_{style}_done"
            if not done_flag.exists():
                print(f"  {task}/{style} ... NOT RUN")
                continue
            stats = parse_jsonl(jsonl_path)
            output = load_output(task, style, stats.get("messages", []))
            if output is None:
                correct, total = 0, len(expected)
                score_str = "NO OUTPUT"
            else:
                correct, total = checker(output, expected, inputs)
                score_str = f"{correct}/{total} ({100*correct//total if total else 0}%)"
            elapsed = timing.get((task, style), 0.0)
            print(f"  {task}/{style} ... in={stats.get('input_tokens',0)//1000}K "
                  f"out={stats.get('output_tokens',0)} cmds={stats.get('num_commands',0)} "
                  f"elapsed={elapsed:.0f}s score={score_str}")
            results.append({
                "task": task,
                "style": style,
                "correct": correct,
                "total": total,
                "score": correct/total if total else 0,
                "elapsed_seconds": elapsed,
                "skill_tokens": skill_tokens.get((task, style), 0),
                "input_tokens": stats.get("input_tokens", 0),
                "output_tokens": stats.get("output_tokens", 0),
                "cached_tokens": stats.get("cached_tokens", 0),
                "reasoning_tokens": stats.get("reasoning_tokens", 0),
                "num_turns": stats.get("num_turns", 0),
                "num_commands": stats.get("num_commands", 0),
            })

    # Compact summary table
    print("\n=== Correctness Summary (% per task × style) ===")
    print(f"{'Task':<26}", end="")
    for s in STYLES:
        print(f"{s:>7}", end="")
    print()
    print("-" * 75)
    by_ts = {(r["task"], r["style"]): r for r in results}
    style_totals = {s: [] for s in STYLES}
    for task in TASKS:
        line = f"{task:<26}"
        for s in STYLES:
            r = by_ts.get((task, s))
            if r:
                line += f"{r['score']*100:>6.0f}%"
                style_totals[s].append(r["score"])
            else:
                line += "      -"
        print(line)
    print("-" * 75)
    line = f"{'Avg across tasks':<26}"
    for s in STYLES:
        ts = style_totals[s]
        avg = sum(ts)/len(ts) if ts else 0
        line += f"{avg*100:>6.0f}%"
    print(line)

    # Time summary per task × style
    print("\n=== Wall-clock time per task × style (seconds) ===")
    print(f"{'Task':<26}", end="")
    for s in STYLES:
        print(f"{s:>7}", end="")
    print()
    print("-" * 75)
    style_times = {s: [] for s in STYLES}
    task_times = {t: [] for t in TASKS}
    for task in TASKS:
        line = f"{task:<26}"
        for s in STYLES:
            r = by_ts.get((task, s))
            if r and r.get("elapsed_seconds", 0) > 0:
                line += f"{r['elapsed_seconds']:>7.0f}"
                style_times[s].append(r["elapsed_seconds"])
                task_times[task].append(r["elapsed_seconds"])
            else:
                line += "      -"
        # Add row sum as 'task total' across styles
        if task_times[task]:
            line += f"   (total {sum(task_times[task]):>5.0f}s)"
        print(line)
    print("-" * 75)
    line = f"{'Total per style (s)':<26}"
    for s in STYLES:
        ts = style_times[s]
        line += f"{sum(ts):>7.0f}"
    print(line)
    line = f"{'Avg per case (s)':<26}"
    for s in STYLES:
        ts = style_times[s]
        avg = sum(ts)/len(ts) if ts else 0
        line += f"{avg:>7.0f}"
    print(line)

    # Skill file token length per task × style
    print("\n=== Skill File Length per task × style (tokens, cl100k_base) ===")
    print(f"{'Task':<26}", end="")
    for s in STYLES:
        print(f"{s:>7}", end="")
    print()
    print("-" * 75)
    style_skill_toks = {s: [] for s in STYLES}
    for task in TASKS:
        line = f"{task:<26}"
        for s in STYLES:
            r = by_ts.get((task, s))
            tok = r.get("skill_tokens", 0) if r else 0
            line += f"{tok:>7d}"
            if tok > 0:
                style_skill_toks[s].append(tok)
        print(line)
    print("-" * 75)
    line = f"{'Avg skill tokens':<26}"
    for s in STYLES:
        ts = style_skill_toks[s]
        avg = sum(ts)/len(ts) if ts else 0
        line += f"{avg:>7.0f}"
    print(line)

    # Token + time summary per style
    print("\n=== Resource Cost per Style (averaged across tasks) ===")
    print(f"{'Style':<6} {'Score%':>8} {'SkillTok':>9} {'InTok(K)':>10} {'OutTok':>9} {'Reason':>8} {'Cmds':>6} {'Time(s)':>9}")
    print("-" * 70)
    for s in STYLES:
        rs = [r for r in results if r["style"] == s]
        if not rs:
            continue
        avg_score = sum(r["score"] for r in rs) / len(rs) * 100
        avg_skill = sum(r.get("skill_tokens", 0) for r in rs) / len(rs)
        avg_in = sum(r["input_tokens"] for r in rs) / len(rs) / 1000
        avg_out = sum(r["output_tokens"] for r in rs) / len(rs)
        avg_reason = sum(r["reasoning_tokens"] for r in rs) / len(rs)
        avg_cmds = sum(r["num_commands"] for r in rs) / len(rs)
        avg_time = sum(r.get("elapsed_seconds", 0) for r in rs) / len(rs)
        print(f"{s:<6} {avg_score:>7.1f}% {avg_skill:>9.0f} {avg_in:>9.1f}K {avg_out:>9.0f} {avg_reason:>8.0f} {avg_cmds:>6.1f} {avg_time:>9.1f}")

    # Efficiency: score per minute of wall time
    print("\n=== Efficiency: % score per case-minute (higher = better) ===")
    print(f"{'Style':<6} {'Score%':>8} {'AvgTime(s)':>12} {'Score/Min':>12}")
    print("-" * 50)
    for s in STYLES:
        rs = [r for r in results if r["style"] == s]
        if not rs:
            continue
        avg_score = sum(r["score"] for r in rs) / len(rs) * 100
        avg_time = sum(r.get("elapsed_seconds", 0) for r in rs) / len(rs)
        score_per_min = (avg_score / (avg_time / 60.0)) if avg_time > 0 else 0
        print(f"{s:<6} {avg_score:>7.1f}% {avg_time:>11.0f}s {score_per_min:>11.2f}")

    summary_path = RESULTS_DIR / "summary.json"
    with open(summary_path, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nSummary saved to {summary_path}")


if __name__ == "__main__":
    main()
