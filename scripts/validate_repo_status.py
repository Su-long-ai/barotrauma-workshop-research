#!/usr/bin/env python3
"""Validate only current repository entrypoints and their checked-in evidence.

No GitHub/Steam HTTP requests, game execution, or historical-document crawl.
"""
import hashlib
import io
import json
import posixpath
import re
import subprocess
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPO = "Su-long-ai/barotrauma-workshop-research"
LINK = re.compile(r"!?\[[^\]\n]+\]\(<?([^\s)<>]+)>?(?:\s+\"[^\"]*\")?\)")
SHA256 = re.compile(r"[a-f0-9]{64}")
REQUIRED_PAGES = (
    "README.md", "STATUS.md", "AGENTS.md", "docs/REPOSITORY_GUIDE.md",
    "docs/WORKFLOW_STANDARD.md", "docs/ROUTE_INDEX.md",
    "docs/BRANCH_RECONCILIATION.md", "docs/templates/ROUTE_STATE_TEMPLATE.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
)
RUNTIME = {"windows_dedicated_server", "true_round_start", "windows_client_visual_and_campaign"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Repository:
    def __init__(self, root):
        self.root = root
        self.remote = {}
        self.checked = set()

    def git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.root, capture_output=True, check=False)
        if result.returncode:
            raise ValueError("Git object not found: " + " ".join(args))
        return result.stdout

    def path(self, path):
        normalized = posixpath.normpath(path)
        require(normalized not in ("..", ".") and not normalized.startswith(("../", "/")),
                f"repositories links must stay inside the repository: {path}")
        p = self.root / normalized
        require(p.resolve().is_relative_to(self.root.resolve()),
                f"local link escapes the repository: {path}")
        return normalized, p

    def branch(self, name):
        # Never use arbitrary URL strings as Git commands/ref arguments.
        require(re.fullmatch(r"[a-zA-Z0-9._/-]+", name) and ".." not in name, f"invalid branch: {name}")
        if name not in self.remote:
            ref = f"refs/remotes/origin/{name}"
            self.remote[name] = self.git("rev-parse", "--verify", ref + "^{commit}").decode().strip()
        return self.remote[name]

    def blob(self, branch, path):
        normalized, _ = self.path(path)
        return self.git("cat-file", "blob", f"{self.branch(branch)}:{normalized}")

    def link(self, source, target):
        parsed = urlsplit(target)
        path = unquote(parsed.path)
        if parsed.netloc:
            prefix = f"/{REPO}/"
            if parsed.hostname != "github.com" or not path.lower().startswith(prefix.lower()):
                return False    # External/Steam links are never fetched.
            kind, _, pointer = path[len(prefix):].partition("/")
            if kind not in {"blob", "tree"}:
                return False    # Only validate content links, not GitHub UI paths.
            # Support an explicitly pinned commit or a configured authority branch.
            refs = sorted(self.remote, key=len, reverse=True)
            if re.match(r"^[a-f0-9]{40}(?:/|$)", pointer):
                sha, _, tail = pointer.partition("/")
            else:
                branch = next((b for b in refs if pointer == b or pointer.startswith(b + "/")), None)
                require(branch is not None, f"{source}: link outside known authority refs: {target}")
                sha, tail = self.branch(branch), pointer[len(branch):].lstrip("/")
            if tail:
                normalized, _ = self.path(tail)
                actual = self.git("cat-file", "-t", f"{sha}:{normalized}").decode().strip()
                require(actual == kind, f"{source}: expected a {kind}, found {actual}: {target}")
            else:
                require(kind == "tree", f"{source}: blob link is missing a path: {target}")
                self.git("rev-parse", "--verify", sha + "^{tree}")
        elif not parsed.scheme and path:
            normalized, local = self.path(posixpath.join(posixpath.dirname(source), path))
            require(local.exists(), f"{source}: broken local link: {normalized}")
        else:
            return False   # Anchor-only links and non-repository URI schemes.
        self.checked.add((source, target))
        return True


def semantic_hash(xml):
    # Match the exact gate generator's canonical JSON representation.
    def node(element):
        return {"tag": element.tag.rsplit("}", 1)[-1], "attrs": sorted(element.attrib.items())}

    doc = {"root": node(xml), "entries": [node(entry) for entry in xml]}
    return hashlib.sha256(json.dumps(doc, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def read_zip_profiles(repo, branch, release):
    path = release["zip_path"]
    repo.path(path)
    size = int(repo.git("cat-file", "-s", f"{repo.branch(branch)}:{path}"))
    require(0 < size <= 100 * 1024 * 1024, "release ZIP outside supported Git blob size")
    packed = repo.blob(branch, path)
    checksum = repo.blob(branch, path + ".sha256").decode().split()
    require(checksum and checksum[0] == hashlib.sha256(packed).hexdigest(),
            "release ZIP does not match its SHA-256 sidecar")
    # Git stores LF, the Windows release ZIP can ship CRLF. Use the actual ZIP
    # bytes for the file checksum and test the semantic fingerprint for both.
    with ZipFile(io.BytesIO(packed)) as archive:
        wanted = {"profiles/" + posixpath.basename(p["profile_path"]) for p in release["exact_profiles"].values()}
        matches = {}
        for info in archive.infolist():
            name = info.filename.replace(chr(92), "/")
            if name not in wanted:
                continue
            require(name not in matches and 0 < info.file_size <= 2 * 1024 * 1024,
                    f"duplicate or oversized ZIP profile: {name}")
            matches[name] = archive.read(info)
        require(wanted == matches.keys(), "exact profile missing from release ZIP")
        return matches


def verify_exact_profiles(repo, branch, project, release):
    release_version = release["game_version"]
    summary = json.loads(repo.blob(branch, release["summary_path"]))
    require(summary["game_version"] == release_version, "release summary/game version disagree")
    reports = release["exact_profiles"]
    require({"MAIN", "FLEET_8"} <= reports.keys(), "missing exact MAIN/FLEET_8 report")
    fingerprints = set()
    zipped = read_zip_profiles(repo, branch, release)
    for role, profile in reports.items():
        report = json.loads(repo.blob(branch, profile["report_path"]))
        require(report["game_version"] == release_version and
                report["source_profile"] == profile["profile_path"], f"{role} report targets another version/profile")
        name = "profiles/" + posixpath.basename(profile["profile_path"])
        raw = zipped[name]
        raw_hash = hashlib.sha256(raw).hexdigest()
        require(raw_hash == report["profile_file_sha256"] == profile["file_sha256"],
                f"{role} stale ZIP profile file SHA-256")
        xml = ET.fromstring(raw)
        checked_in = ET.fromstring(repo.blob(branch, profile["profile_path"]))
        semantic = profile["semantic_sha256"]
        require(SHA256.fullmatch(semantic) and
                report["profile_semantic_sha256"] == semantic_hash(xml) == semantic_hash(checked_in) == semantic
                and semantic not in fingerprints, f"{role} invalid, stale or duplicate profile semantic SHA-256")
        fingerprints.add(semantic)
        counts = Counter(entry.tag.rsplit("}", 1)[-1] for entry in xml)
        breakdown = dict(vanilla=counts["Vanilla"], workshop=counts["Workshop"], local_support=counts["Local"])
        require(profile["entry_breakdown"] == breakdown and len(xml) == sum(breakdown.values()) ==
                report["profile_entry_count"] == profile["entries"], f"{role} XML entries/counts disagree")
        require(breakdown == dict(vanilla=report["vanilla_entry_count"], workshop=report["workshop_count"],
                                  local_support=report["local_support_count"]), f"{role} evidence counts disagree")
        require(type(profile["fleet_ships"]) is int and profile["fleet_ships"] > 0, f"{role} invalid fleet size")
        if role in ("MAIN", "FLEET_8"):
            summary_profile = summary[{"MAIN": "main_profile", "FLEET_8": "fleet8_profile"}[role]]
            require(summary_profile["compatibility_report_path"] == profile["report_path"] and
                    summary_profile["profile_entries"] == profile["entries"] and
                    summary_profile["ship_count"] == profile["fleet_ships"], f"{role} release summary disagrees")

        static = report["crossroute_static_audit"]
        require(profile["static_pass"] is static["pass"] and profile["static_errors"] == static["errors"]
                and profile["static_warnings"] == static["warnings"], f"{role} static status disagrees with source")
        require(profile["installer_smoke"] == report["installer_smoke"]["status"],
                f"{role} installer smoke status disagrees with source")
        require(RUNTIME <= profile["runtime"].keys() and profile["runtime"] == report["exact_profile_runtime"],
                f"{role} exact runtime status disagrees with source; smoke/static evidence cannot prove runtime")
        require(profile["workshop_required_items"] == report["steam_workshop_required_items_metadata"],
                f"{role} Workshop metadata result disagrees with source")
    main_profile = reports["MAIN"]
    require(main_profile["entry_breakdown"] == release["profile_entry_breakdown"]
            and main_profile["entries"] == release["main_entries"] == summary["main_entries"]
            and main_profile["fleet_ships"] == release["fleet_ships_in_main"], "MAIN summary disagrees with exact profile")
    for key, root_key in (("workshop", "main_workshop_count"), ("local_support", "main_local_support_count"),
                          ("vanilla", "vanilla_entry_count")):
        require(main_profile["entry_breakdown"][key] == release[root_key], f"MAIN {root_key} disagrees")
    require((release["exact_zip_client_acceptance"] == "PASS") ==
            (main_profile["runtime"]["windows_client_visual_and_campaign"] == "PASS"),
            "one-click ZIP client acceptance disagrees with the exact MAIN report")


def validate(root=ROOT):
    repo = Repository(root)
    status = json.loads((root / "STATUS.json").read_text(encoding="utf-8"))
    require(status["schema_version"] == 1, "unsupported STATUS.json schema_version")
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", status["updated_at"]), "updated_at must be YYYY-MM-DD")
    date.fromisoformat(status["updated_at"])
    a, release, steam, gates = (status[key] for key in ("authority", "release", "steam_collection", "gates"))
    product_target = json.loads((root / "docs/governance/PRODUCT_TARGET.json").read_text(encoding="utf-8"))
    require(status["project"]["game_version"] == product_target["game_version"],
            "current project/game version disagrees with PRODUCT_TARGET")
    require(re.fullmatch(r"\d+\.\d+\.\d+\.\d+", str(release.get("game_version") or "")),
            "historical release must bind its own game_version")
    branches = [a[f"{r}_branch"] for r in ("default", "integration", "release")]
    require(len(set(branches)) == 3 and branches[-1] == release["branch"], "authority branch roles disagree")
    for branch in branches:
        repo.branch(branch)
    require(a["branch_reconciliation"]["safe_to_force_reset_main"] is False, "diverged main must remain protected")
    require(steam["visibility"] == "Private" and steam["privacy_changed"] is False,
            "the canonical Steam collection must remain Private")
    require(steam["public_manifest_present"] == steam["public_manifest_count"] - steam["missing_count"]
            and steam["actual_member_count"] == steam["public_manifest_present"] +
            steam["private_owner_support_count"] + steam["duplicate_count"], "Steam collection counts disagree")
    for key in ("public_manifest_present", "public_manifest_count", "actual_member_count",
                "private_owner_support_count", "missing_count", "duplicate_count"):
        require(type(steam[key]) is int and steam[key] >= 0, f"invalid Steam count: {key}")

    allowed = {"READY", "PASS", "BLOCKED", "PENDING", "OPTIONAL", "EXPERIMENTAL",
               "ISOLATED_EXPERIMENTAL", "HOLD", "FAIL", "STALE"}
    require({"CORE", "FULL", "COMBAT", "FLEET", "EXPERIMENTAL"} <= gates["promotion"].keys()
            and set(gates["promotion"].values()) <= allowed, "unknown/missing promotion state")

    for page in REQUIRED_PAGES:
        text = (root / page).read_text(encoding="utf-8")
        require(not re.search(r"\\n(?:[-|#]|$)", text, re.M), f"{page}: literal newline splits Markdown")
        targets = LINK.findall(text)
        for target in targets:
            repo.link(page, target)
        if page == "README.md":
            required = {"STATUS.md", "STATUS.json", "AGENTS.md", "docs/ROUTE_INDEX.md",
                        "docs/BRANCH_RECONCILIATION.md", "docs/WORKFLOW_STANDARD.md"}
            require(required <= set(targets), "README missing a direct current-status or governance link")
            readme_targets = set(targets)
        if page == "docs/ROUTE_INDEX.md":
            route_targets = set(targets)

    navigation = status["navigation"]
    for target in navigation.values():
        require(repo.link("STATUS.json", target), f"navigation is not a repository path: {target}")
    require(navigation["release_readme"] in readme_targets
            and navigation["integration_status"] in route_targets, "missing authority links in homepage/route index")

    routes = status["route_entries"]
    require(routes.keys() == status["route_summary"].keys(), "route summaries and current state files do not match")
    require(len(routes.values()) == len(set(routes.values())), "routes must use separate current state files")
    for route, target in routes.items():
        require(target.endswith("/STATE.md") and target in route_targets and repo.link("STATUS.json", target),
                f"{route}: canonical route state is missing from the route index")

    verify_exact_profiles(repo, release["branch"], status["project"], release)
    print(f"PASS: {len(repo.checked)} repository links; {len(routes)} route state files; "
          f"{len(release['exact_profiles'])} exact release profiles matched to evidence")
    for branch, sha in sorted(repo.remote.items()):
        print(f"  {branch}: {sha}")


if __name__ == "__main__":
    try:
        validate()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ET.ParseError, BadZipFile) as exc:
        raise SystemExit(f"FAIL: {exc}") from None
