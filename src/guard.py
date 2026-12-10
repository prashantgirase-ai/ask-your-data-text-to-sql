"""SQL safety checks. Never rely on the prompt alone: parse the SQL and allow only a single SELECT."""
import sqlglot
from sqlglot import exp

FORBIDDEN = (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create, exp.Alter, exp.Command, exp.Pragma)


class UnsafeSQL(Exception):
    pass


def validate(sql: str, max_rows: int = 500) -> str:
    sql = sql.strip().rstrip(";")
    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except sqlglot.errors.ParseError as e:
        raise UnsafeSQL(f"Could not parse SQL: {e}")
    if len(statements) != 1:
        raise UnsafeSQL("Only a single statement is allowed.")
    tree = statements[0]
    if not isinstance(tree, (exp.Select, exp.Union, exp.With)) and tree.find(exp.Select) is None:
        raise UnsafeSQL("Only SELECT queries are allowed.")
    if any(tree.find(t) for t in FORBIDDEN):
        raise UnsafeSQL("Data-modifying statements are not allowed.")
    if tree.args.get("limit") is None and isinstance(tree, exp.Select):
        tree = tree.limit(max_rows)
    return tree.sql(dialect="sqlite")
