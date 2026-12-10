"""The landing page (site/): facts match the repository, nothing external, translations complete, safe hosting."""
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


def test_the_site_files_exist():
    """ST-012/AC-1: page, styles, script, favicon, share image, robots and the hosting files."""
    for name in ("index.html", "style.css", "app.js", "favicon.svg", "og.png", "robots.txt",
                 "infra/template.yaml", "deploy.sh", "README.md"):
        assert (SITE / name).is_file(), name


def fact(html, key):
    m = re.search(rf'data-fact="{key}"[^>]*>(\d+)<', html)
    assert m, f"fact {key} missing"
    return int(m.group(1))


def test_the_numbers_on_the_page_match_the_repository():
    """ST-012/AC-1: skills, document skills, execution skills, disciplines and roles are not made up."""
    html = read("index.html")
    skills = sorted(p.name for p in SKILLS_DIR.glob("cp-*") if (p / "SKILL.md").is_file())
    documents = {"cp-orchestrator", "cp-environment", "cp-business-modeling", "cp-requirements",
                 "cp-analysis-design", "cp-implementation", "cp-test", "cp-ccm", "cp-deployment"}
    assert fact(html, "skills") == len(skills)
    assert fact(html, "document-skills") == len(documents & set(skills))
    assert fact(html, "execution-skills") == len(set(skills) - documents)
    assert fact(html, "disciplines") == 9 and fact(html, "roles") == 21


def test_every_skill_is_presented():
    """ST-012/AC-1: each cp-* skill appears by name."""
    html = read("index.html")
    for p in sorted(SKILLS_DIR.glob("cp-*")):
        if (p / "SKILL.md").is_file():
            assert f"<code>{p.name}</code>" in html, p.name


def test_the_install_commands_are_the_ones_of_the_readme():
    """ST-012/AC-1: what the page tells people to run is what the README says."""
    html, readme = read("index.html"), (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    for cmd in ("git clone https://github.com/renatohorta/core-product-skills.git",
                "bash scripts/install.sh --claude"):
        assert cmd in html and cmd in readme.replace("core-poroduct-skills", "core-product-skills")


def test_nothing_is_loaded_from_outside():
    """ST-012/AC-2: no external fonts, scripts, styles, images or trackers; only links to the repository."""
    html, css, js = read("index.html"), read("style.css"), read("app.js")
    for text, label in ((html, "html"), (css, "css"), (js, "js")):
        assert not re.search(r"(src|srcset|action)=[\"']?https?:", text), label
        assert not re.search(r"url\(\s*[\"']?https?:", text), label
        assert "@import" not in text, label
        assert not re.search(r"\b(fetch|XMLHttpRequest|sendBeacon|WebSocket)\b", text if label == "js" else ""), label
    assert "<link" in html and not re.search(r"<link[^>]+href=[\"']https?:", html)
    assert not re.search(r"<script(?![^>]*src=\"app\.js\")[^>]*>", html)              # no inline script
    for url in re.findall(r"href=\"(https?://[^\"]+)\"", html):
        assert any(host in url for host in ALLOWED_HOSTS) or "creativecommons.org" in url, url


def test_page_metadata_for_search_and_sharing():
    """ST-012/AC-2: language, title, description and Open Graph / Twitter tags."""
    html = read("index.html")
    assert '<html lang="pt-BR"' in html
    assert re.search(r"<title>[^<]{20,70}</title>", html)
    assert re.search(r'<meta name="description" content="[^"]{80,200}"', html)
    for prop in ("og:title", "og:description", "og:image", "og:type"):
        assert f'property="{prop}"' in html
    assert 'name="twitter:card"' in html and 'name="viewport"' in html


def test_accessibility_basics():
    """ST-012/AC-2: skip link, one h1, labelled landmarks, alt text, reduced motion and visible focus."""
    html, css = read("index.html"), read("style.css")
    assert 'class="skip"' in html and html.count("<h1") == 1
    assert "<main" in html and "<nav" in html and "<footer" in html
    assert not re.search(r"<img(?![^>]*\balt=)", html)
    assert "prefers-reduced-motion" in css and ":focus-visible" in css


def test_every_translatable_text_has_an_english_version():
    """ST-012/AC-1: each data-k in the page has an entry in the EN dictionary, and none is left over."""
    html, js = read("index.html"), read("app.js")
    used = set(re.findall(r'data-k="([^"]+)"', html))
    block = js[js.index("const EN = ") + len("const EN = "):]
    block = block[:block.index("\n};")] + "\n}"
    defined = set(re.findall(r'^\s{2}"([^"]+)":', block, flags=re.M))
    assert used, "no translatable text"
    assert used - defined == set(), f"missing EN: {sorted(used - defined)[:5]}"
    assert defined - used == set(), f"unused EN: {sorted(defined - used)[:5]}"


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
