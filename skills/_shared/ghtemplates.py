"""cp-backlog --github-templates: copy Issue forms, the PR template and CODEOWNERS into a repository (ST-018)."""
import re
from pathlib import Path

OWNER = re.compile(r"^@[\w.-]+(/[\w.-]+)?$")


class TemplatesError(Exception):
    pass


def plan(assets: Path, target: Path, owners=None) -> list:
    """[(relative path, action, text)] with action create | exists | skip."""
    src = Path(assets)
    if not src.is_dir():
        raise TemplatesError(f"templates not found: {src}")
    owners = [o.strip() for o in (owners or "").split(",") if o.strip()]
    for o in owners:
        if not OWNER.match(o):
            raise TemplatesError(f"invalid owner {o!r} (use @login or @org/team)")
    out = []
    for f in sorted(p for p in src.rglob("*") if p.is_file()):
        rel = f.relative_to(src)
        text = f.read_text(encoding="utf-8")
        if rel.name == "CODEOWNERS":
            if not owners:
                out.append(((Path(".github") / rel).as_posix(), "skip", "falta --owners @login[,@outro]"))
                continue
            text = text.replace("@OWNER", " ".join(owners))
        dest = Path(target) / ".github" / rel
        out.append(((Path(".github") / rel).as_posix(), "exists" if dest.exists() else "create", text))
    return out


def run(assets, target, owners=None, *, yes=False, out=print) -> list:
    target = Path(target)
    if not target.is_dir():
        raise TemplatesError(f"not a directory: {target}")
    items = plan(assets, target, owners)
    for rel, action, text in items:
        out(f"- {action:<6} {rel}" + (f"  ({text})" if action == "skip" else ""))
    if not yes:
        out("Nada foi escrito. Rode de novo com --yes para aplicar.")
        return items
    made = 0
    for rel, action, text in items:
        if action == "create":
            dest = target / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
            made += 1
    out(f"Aplicado: {made} arquivos criados; os que já existiam não foram tocados.")
    return items
