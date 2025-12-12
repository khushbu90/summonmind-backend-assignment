from fastapi import FastAPI
from pydantic import BaseModel
import ast
from typing import Any, Dict, List
import re

app = FastAPI()

# Allowed AST nodes for safe rule evaluation
ALLOWED_AST_NODES = (
    ast.Expression, ast.BoolOp, ast.Compare, ast.Name, ast.Load,
    ast.Constant, ast.BinOp, ast.UnaryOp, ast.And, ast.Or, ast.Not,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Gt, ast.GtE,
    ast.Lt, ast.LtE, ast.Eq, ast.NotEq
)

def safe_eval(expr: str, context: Dict[str, Any]):
    tree = ast.parse(expr, mode='eval')
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_AST_NODES):
            raise ValueError("Unsafe expression detected")
    return eval(compile(tree, "<string>", "eval"), {"__builtins__": {}}, context)

PLACEHOLDER = re.compile(r"{{\s*([^}]+)\s*}}")

def resolve_computed(template: str, data: Dict[str, Any], computed: Dict[str, str], depth=0):
    if depth > 5:
        raise RecursionError("Max evaluation depth reached")

    def replace(match):
        key = match.group(1)
        if key in computed:
            return resolve_computed(computed[key], data, computed, depth + 1)
        return str(data.get(key, ""))

    return PLACEHOLDER.sub(replace, template)

class Rule(BaseModel):
    id: str
    level: str
    field: str
    condition: str
    action: str

class RequestModel(BaseModel):
    schema: Dict[str, Any]
    rules: List[Rule]
    data: Dict[str, Any]

@app.post("/validate")
def validate(req: RequestModel):
    schema = req.schema
    rules = req.rules
    data = dict(req.data)

    # 1. Schema validation
    errors = []
    for field, dtype in schema.get("fields", {}).items():
        if field not in data:
            errors.append({"field": field, "message": "missing field"})
            continue

        type_map = {"string": str, "number": (int, float), "boolean": bool}
        if not isinstance(data[field], type_map.get(dtype, str)):
            errors.append({"field": field, "message": "type mismatch"})

    if errors:
        return {"errors": errors}

    # 2. Computed fields
    computed = schema.get("computed", {})
    try:
        for key, template in computed.items():
            data[key] = resolve_computed(template, data, computed)
    except RecursionError:
        return {"error": "Max evaluation depth reached"}

    # 3. Rule evaluation
    rule_errors = []
    for rule in rules:
        value = data.get(rule.field)

        try:
            ok = safe_eval(rule.condition, {"value": value, "data": data})
        except Exception:
            rule_errors.append({"rule": rule.id, "message": "Invalid condition"})
            continue

        if rule.action == "validate" and not ok:
            rule_errors.append({
                "rule": rule.id,
                "field": rule.field,
                "message": "Rule failed"
            })

    if rule_errors:
        return {"errors": rule_errors}

    return {"validatedData": data}
