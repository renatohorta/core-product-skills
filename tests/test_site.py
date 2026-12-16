"""The landing page (landing/ and site/): facts match the repository, nothing external, safe hosting."""
import json
import re

import pytest

from conftest import REPO_ROOT, SKILLS_DIR

SITE = REPO_ROOT / "site"
ALLOWED_HOSTS = ("github.com/renatohorta/core-product-skills",)


def local_banned_terms():
    """Names that must never be published, from the local untracked .staging/banned-terms.txt (if present)."""
    f = REPO_ROOT / ".staging" / "banned-terms.txt"
    return [t.strip().lower() for t in f.read_text(encoding="utf-8").splitlines() if t.strip()] if f.is_file() else []


def read(name):
    return (SITE / name).read_text(encoding="utf-8")


LANDING = REPO_ROOT / "landing"
PAGE = LANDING / "src" / "routes" / "index.tsx"
ROOT_ROUTE = LANDING / "src" / "routes" / "__root.tsx"
DOCUMENT_SKILLS = {"cp-orchestrator", "cp-environment", "cp-business-modeling", "cp-requirements",
                   "cp-analysis-design", "cp-implementation", "cp-test", "cp-ccm", "cp-deployment"}


def page():
    return PAGE.read_text(encoding="utf-8")


def skills_in_repo():
    return sorted(p.name for p in SKILLS_DIR.glob("cp-*") if (p / "SKILL.md").is_file())


def test_the_site_files_exist():
    """ST-012/AC-1: the page sources (landing/) and the hosting files (site/)."""
    for path in (PAGE, ROOT_ROUTE, LANDING / "package.json", LANDING / "src" / "styles.css",
                 LANDING / "public" / "favicon.svg", LANDING / "public" / "robots.txt"):
        assert path.is_file(), path
    for name in ("og.png", "infra/template.yaml", "deploy.sh", "README.md", "tools/csp_hashes.py"):
        assert (SITE / name).is_file(), name


def test_the_numbers_on_the_page_match_the_repository():
    """ST-012/AC-1: skills, disciplines and roles are not made up."""
    html = page()
    stats = dict((label, int(n)) for n, label in re.findall(r'\["(\d+)\+?", "([^"]+)"\]', html.split("const stats")[1].split("as const")[0]))
    assert stats["skills"] == len(skills_in_repo())
    assert stats["disciplinas RUP"] == 9 and stats["papéis"] == 21
    assert f"{len(skills_in_repo())} skills, uma instalação" in html


def test_every_skill_is_presented():
    """ST-012/AC-1: each cp-* skill appears by name, in the right group."""
    html = page()
    lists = {name: set(re.findall(r'"(cp-[a-z-]+)"', html.split(f"const {name} = ")[1].split("];")[0]))
             for name in ("execution", "rup")}
    skills = set(skills_in_repo())
    assert lists["rup"] == DOCUMENT_SKILLS & skills
    assert lists["execution"] == skills - DOCUMENT_SKILLS


def test_changelog_is_dated_newest_first_and_written_for_the_business():
    """The changelog covers the project since its creation, in plain business language and without internal jargon."""
    html = page()
    block = html.split("const changelog = [")[1].split("] as const;")[0]
    entries = re.findall(r'\["(\d{4}-\d{2}-\d{2})", "([^"]+)", "([^"]+)", "([^"]+)"\]', block)
    assert len(entries) >= 6
    dates = [e[0] for e in entries]
    assert dates == sorted(dates, reverse=True) and dates[-1] == "2026-08-18"
    assert 'id="changelog"' in html and 'href="#changelog"' in html
    text = " ".join(" ".join(e[2:]) for e in entries).lower()
    for jargon in ("adr-", "pull request", "commit", "refactor", "ci/cd", "tdd", "python", "mutation", *local_banned_terms()):
        assert jargon not in text, jargon


def test_the_install_commands_are_the_ones_of_the_readme():
    """ST-012/AC-1: what the page tells people to run is what the README says."""
    html, readme = page(), (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert 'const GITHUB = "https://github.com/renatohorta/core-product-skills"' in html
    assert "git clone {GITHUB}.git" in html and "bash scripts/install.sh --claude" in html
    for cmd in ("git clone https://github.com/renatohorta/core-product-skills.git", "bash scripts/install.sh --claude"):
        assert cmd in readme.replace("core-poroduct-skills", "core-product-skills")


def test_the_plugin_install_lines_are_the_ones_of_the_readme():
    """The two-line plugin install shown on the page is what the README says, and the marketplace names match."""
    html, readme = page(), (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    market = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    plugin = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    add = "/plugin marketplace add renatohorta/core-product-skills"
    install = f"/plugin install {plugin['name']}@{market['name']}"
    for cmd in (add, install):
        assert cmd in html and cmd in readme, cmd


def test_nothing_is_loaded_from_outside():
    """ST-012/AC-2: no external fonts, scripts, styles, images or trackers; only links to the repository."""
    sources = [p for p in (LANDING / "src").rglob("*") if p.suffix in {".ts", ".tsx", ".css"} and p.name not in {"routeTree.gen.ts", "server.ts"}]   # server.ts only runs at build time
    assert sources
    for path in sources:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"url\(\s*[\"']?https?:", text), path
        assert not re.search(r"@import\s+(url\()?[\"']https?:", text), path
        assert "fonts.googleapis" not in text and "fonts.gstatic" not in text, path
        assert not re.search(r"\b(fetch|XMLHttpRequest|sendBeacon|WebSocket)\(", text), path
    for text in (page(), ROOT_ROUTE.read_text(encoding="utf-8")):
        for url in re.findall(r"https?://[^\"'\s)<>{}]+", text):
            assert any(host in url for host in ALLOWED_HOSTS) or url == "https://coreproduct.io/og.png", url


def test_the_build_never_inlines_assets_as_data_uris():
    """The hosting policy (font-src 'self') blocks data: fonts, so the build must emit files."""
    assert "assetsInlineLimit: 0" in (LANDING / "vite.config.ts").read_text(encoding="utf-8")


def test_page_metadata_for_search_and_sharing():
    """ST-012/AC-2: language, title, description and Open Graph / Twitter tags."""
    root, html = ROOT_ROUTE.read_text(encoding="utf-8"), page()
    assert '<html lang="pt-BR"' in root
    assert re.search(r'title: "[^"]{20,70}"', html)
    assert re.search(r'name: "description",\s+content:\s+"[^"]{80,200}"', html)
    for prop in ("og:title", "og:description", "og:type"):
        assert f'property: "{prop}"' in root, prop
    assert 'property: "og:image", content: "https://coreproduct.io/og.png"' in html
    assert 'name: "twitter:card"' in root and 'name: "viewport"' in root


def test_accessibility_basics():
    """ST-012/AC-2: landmarks, one h1, reduced motion, accessible names for icon buttons and the logo."""
    html = page()
    assert html.count("<h1") == 1
    assert "<main" in html and "<nav" in html and "<footer" in html and "<header" in html
    assert "prefers-reduced-motion" in (LANDING / "src" / "styles.css").read_text(encoding="utf-8")
    assert "aria-label" in (LANDING / "src" / "components" / "ThemeToggle.tsx").read_text(encoding="utf-8")
    assert "aria-label" in (LANDING / "src" / "components" / "Logo.tsx").read_text(encoding="utf-8")


def test_csp_hashes_cover_every_inline_script_and_nothing_else():
    """The hosting policy allows inline scripts only by hash, never 'unsafe-inline'."""
    import hashlib, base64, importlib.util
    spec = importlib.util.spec_from_file_location("csp_hashes", SITE / "tools" / "csp_hashes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    html = '<script src="/a.js"></script><script>var a=1</script><script type="application/json">{}</script><script> </script>'
    expected = {"'sha256-" + base64.b64encode(hashlib.sha256(b).digest()).decode() + "'" for b in (b"var a=1", b"{}")}
    assert set(mod.inline_script_hashes(html)) == expected
    template = read("infra/template.yaml")
    assert "script-src 'self' ${ScriptHashes}" in template and "unsafe-inline" in template
    assert "script-src 'self' 'unsafe-inline'" not in template


def test_hosting_template_keeps_the_bucket_private_and_sets_security_headers():
    """ST-012/AC-3: private bucket, CloudFront with OAC, HTTPS only, CSP and the usual headers."""
    t = read("infra/template.yaml")
    assert "BlockPublicAcls: true" in t and "RestrictPublicBuckets: true" in t
    assert "OriginAccessControl" in t and "ViewerProtocolPolicy: redirect-to-https" in t
    for header in ("ContentSecurityPolicy", "StrictTransportSecurity", "ContentTypeOptions", "FrameOptions",
                   "ReferrerPolicy", "frame-ancestors 'none'", "script-src 'self'", "connect-src 'none'"):
        assert header in t, header
    assert "AWS::S3::BucketPolicy" in t and "cloudfront.amazonaws.com" in t
    assert "PublicAccessBlockConfiguration" in t


def test_deploy_script_confirms_the_account_before_touching_anything():
    """ST-012/AC-3: it prints the account and stops unless it is the one the user named."""
    s = read("deploy.sh")
    assert "set -euo pipefail" in s
    assert s.index("sts get-caller-identity") < s.index("s3 sync")
    assert "EXPECTED_ACCOUNT" in s and "exit 1" in s
    assert "cloudfront create-invalidation" in s
    assert s.index("npm run build") < s.index("cloudformation deploy")      # the hashes come from the build


# ─── the presentation deck (site/deck) ─────────────────────────────────────

DECK = SITE / "deck"


def test_the_deck_is_published_and_fits_the_hosting_policy():
    """It lives with the site, loads nothing from outside and has no inline <style> or <script> (the CSP forbids both)."""
    for name in ("index.html", "deck.css", "deck.js", "core-product-skills.pdf"):
        assert (DECK / name).is_file(), name
    html = (DECK / "index.html").read_text(encoding="utf-8")
    assert "<style" not in html and not re.search(r"<script(?![^>]*src=\"deck\.js\")[^>]*>", html)
    assert not re.search(r"(src|srcset)=[\"']?https?:", html) and not re.search(r"<link[^>]+href=[\"']https?:", html)
    assert html.count('class="slide') >= 20
    assert "style-src-attr 'unsafe-inline'" in read("infra/template.yaml")


def test_the_public_deck_carries_no_company_data():
    """The version for the repository must not name an organization or quote numbers taken from one."""
    text = "".join((DECK / n).read_text(encoding="utf-8") for n in ("index.html", "deck.css", "deck.js")).lower()
    for forbidden in ("16.312", "221 repositórios", "910 prs", "37 achados", "373 →", "4.500", *local_banned_terms()):
        assert forbidden not in text, forbidden


def test_the_deck_presents_the_built_github_board_with_its_real_command():
    """Honesty check: the deck names the real command and no longer calls the board under construction."""
    html = (DECK / "index.html").read_text(encoding="utf-8")
    assert "cp-backlog --github" in html and "--project" in html
    assert "em construção" not in html
