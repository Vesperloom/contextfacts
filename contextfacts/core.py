"""Core logic: turn an MCP config, a tools/list dump, a skill folder or
any text into a 'Context Facts' label.

Token counts are estimates (characters / 4, the common rough heuristic).
They are labelled as estimates everywhere they are shown.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

# Capability "allergens": things a tool can do to your machine or accounts.
ALLERGEN_PATTERNS: dict[str, str] = {
    "writes files": r"\b(write|edit|save|upload|move|rename|create_or_update_file|push_files)\b",
    "deletes": r"\b(delete|remove|destroy|drop|purge|erase)\b",
    "runs shell commands": r"\b(shell|bash|terminal|command|exec|execute|subprocess|script)\b",
    "network access": r"\b(http|https|fetch|request|api|url|download|web)\b",
    "sends messages": r"\b(send|post|publish|email|message|notify|tweet)\b",
    "payments": r"\b(pay|payment|charge|checkout|invoice|billing|refund)\b",
    "database": r"\b(database|sql|postgres|mysql|sqlite|mongodb)\b",
    "reads files": r"\b(read|get|list|search)\w*\s+(\w+\s+){0,3}(file|files|directory|folder|contents)\b|get_file_contents|list_directory|read_file",
}


def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 characters per token for English/JSON."""
    return math.ceil(len(text) / 4) if text else 0


@dataclass
class Ingredient:
    name: str
    tokens: int
    allergens: list[str] = field(default_factory=list)


@dataclass
class Label:
    name: str
    kind: str  # "mcp-server" | "skill" | "text" | "config"
    total_tokens: int
    ingredients: list[Ingredient] = field(default_factory=list)
    context_window: int = 200_000
    note: str = ""

    @property
    def percent_daily_value(self) -> float:
        """Share of the context window eaten before the first prompt."""
        return round(100 * self.total_tokens / self.context_window, 2) if self.context_window else 0.0

    @property
    def grade(self) -> str:
        t = self.total_tokens
        if t < 1_000:
            return "A"
        if t < 3_000:
            return "B"
        if t < 7_000:
            return "C"
        if t < 15_000:
            return "D"
        return "E"

    @property
    def allergens(self) -> list[str]:
        seen: list[str] = []
        for ing in self.ingredients:
            for a in ing.allergens:
                if a not in seen:
                    seen.append(a)
        return seen

    @property
    def heaviest(self) -> Ingredient | None:
        return max(self.ingredients, key=lambda i: i.tokens, default=None)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["percent_daily_value"] = self.percent_daily_value
        data["grade"] = self.grade
        data["allergens"] = self.allergens
        data["token_estimate"] = True
        return data


def detect_allergens(text: str) -> list[str]:
    lowered = text.lower()
    return [name for name, pattern in ALLERGEN_PATTERNS.items()
            if re.search(pattern, lowered)]


def _tool_ingredient(tool: dict) -> Ingredient:
    name = str(tool.get("name", "unnamed-tool"))
    description = str(tool.get("description", ""))
    schema = tool.get("inputSchema") or tool.get("input_schema") or tool.get("parameters") or {}
    compact = json.dumps(tool, separators=(",", ":"), ensure_ascii=False)
    return Ingredient(
        name=name,
        tokens=estimate_tokens(compact),
        allergens=detect_allergens(f"{name} {description}"),
    )


def label_from_tools(name: str, tools: list[dict], context_window: int = 200_000) -> Label:
    ingredients = sorted((_tool_ingredient(t) for t in tools),
                         key=lambda i: -i.tokens)
    return Label(
        name=name, kind="mcp-server",
        total_tokens=sum(i.tokens for i in ingredients),
        ingredients=ingredients, context_window=context_window,
    )


def extract_tools(data) -> list[dict] | None:
    """Accept common tools/list shapes."""
    if isinstance(data, list) and data and isinstance(data[0], dict) and "name" in data[0]:
        return data
    if isinstance(data, dict):
        if isinstance(data.get("tools"), list):
            return data["tools"]
        result = data.get("result")
        if isinstance(result, dict) and isinstance(result.get("tools"), list):
            return result["tools"]
    return None


def label_from_config(name: str, config: dict, context_window: int = 200_000) -> Label:
    """Label from an mcpServers config entry (no tool schemas available)."""
    compact = json.dumps(config, separators=(",", ":"), ensure_ascii=False)
    command = " ".join([str(config.get("command", ""))] +
                       [str(a) for a in config.get("args", []) if isinstance(config.get("args"), list)])
    return Label(
        name=name, kind="config",
        total_tokens=estimate_tokens(compact),
        ingredients=[Ingredient(name=command.strip() or "server entry",
                                tokens=estimate_tokens(compact),
                                allergens=detect_allergens(command))],
        context_window=context_window,
        note="Config footprint only. For the real serving size, feed ContextFacts "
             "the server's tools/list output — tool schemas are where the tokens live.",
    )


def label_from_skill(path: Path, context_window: int = 200_000) -> Label:
    ingredients: list[Ingredient] = []
    total = 0
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        if file.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".zip", ".pdf"}:
            continue
        try:
            text = file.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        tokens = estimate_tokens(text)
        total += tokens
        ingredients.append(Ingredient(
            name=str(file.relative_to(path)), tokens=tokens,
            allergens=detect_allergens(text[:4000]),
        ))
    ingredients.sort(key=lambda i: -i.tokens)
    return Label(name=path.name, kind="skill", total_tokens=total,
                 ingredients=ingredients, context_window=context_window)


def label_from_text(name: str, text: str, context_window: int = 200_000) -> Label:
    tokens = estimate_tokens(text)
    return Label(
        name=name, kind="text", total_tokens=tokens,
        ingredients=[Ingredient(name="pasted text", tokens=tokens,
                                allergens=detect_allergens(text[:4000]))],
        context_window=context_window,
    )


def load_labels(path: Path, context_window: int = 200_000) -> list[Label]:
    """Load one or more labels from a file or folder."""
    if path.is_dir():
        return [label_from_skill(path, context_window)]
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            data = None
        if data is not None:
            tools = extract_tools(data)
            if tools is not None:
                return [label_from_tools(path.stem, tools, context_window)]
            if isinstance(data, dict) and isinstance(data.get("mcpServers"), dict):
                return [label_from_config(name, cfg, context_window)
                        for name, cfg in data["mcpServers"].items()
                        if isinstance(cfg, dict)]
    return [label_from_text(path.stem, text, context_window)]
