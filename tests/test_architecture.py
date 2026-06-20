import ast
from pathlib import Path


def test_domain_does_not_import_infrastructure_or_frameworks() -> None:
    domain_root = Path("src/dd_arch/domain")
    forbidden_prefixes = (
        "dd_arch.infrastructure",
        "dd_arch.trigger",
        "dd_arch.app",
        "fastapi",
        "sqlalchemy",
        "mcp",
    )

    violations: list[str] = []
    for path in domain_root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            module: str | None = None
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module = alias.name
                    if module.startswith(forbidden_prefixes):
                        violations.append(f"{path}:{node.lineno} imports {module}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                module = node.module
                if module.startswith(forbidden_prefixes):
                    violations.append(f"{path}:{node.lineno} imports {module}")

    assert violations == []
