#!/usr/bin/env python3
"""Build/check a small private design catalog; no search or asset execution.

The library contains provenance.json and assets/<id>/asset.json. Provenance pins
local packages by manifest hash, authors, sources and evidence. Asset records
declare name/scenes, what/when/how/effects, avoid, preview, rules, sources and an
acceptance reference. References use package_id/file; hashes come from the pinned
manifest. Effects reuse observed/declared/inferred/unknown/proposed semantics.
Optional motion_usage lists ux/video under the motion scene; it describes use,
not acceptance or this task's delivery capabilities.
Only build writes catalog.md. check is read-only. Neither command issues design
acceptance or is a prerequisite for original design work.
"""
import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import quote

STATUSES = {"observed", "declared", "inferred", "unknown", "proposed"}
SCENES = {"ppt", "ui", "web", "motion"}
IDENTIFIER = re.compile(r"[a-z][a-z0-9]*(?:[.-][a-z0-9]+)*")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, at):
    require(isinstance(value, str) and bool(value.strip()), at + ": nonempty text required")


def strings(value, at, empty=False):
    require(isinstance(value, list) and (empty or bool(value)) and
            all(isinstance(v, str) and v.strip() for v in value), at + ": text list required")
    require(len(value) == len(set(value)), at + ": duplicate values")


def rows(value, at):
    require(isinstance(value, list) and all(isinstance(r, dict) for r in value), at + ": object list required")
    ids = [r.get("id") for r in value]
    require(all(isinstance(i, str) and IDENTIFIER.fullmatch(i) for i in ids), at + ": invalid ID")
    require(len(ids) == len(set(ids)), at + ": duplicate ID")
    return {r["id"]: r for r in value}


def confined(root, relative):
    text(relative, "file")
    part = Path(relative)
    require(not part.is_absolute() and ".." not in part.parts and "\\" not in relative, "file escapes package")
    target = root / part
    require(not target.is_symlink(), "symlinked file is not a bound artifact")
    require(target.resolve().is_relative_to(root.resolve()), "file escapes package")
    require(target.is_file(), "missing file: " + relative)
    return target


class Library:
    def __init__(self, root):
        self.root = Path(root).absolute()
        self.hashes, self.json_cache = {}, {}
        self.packages, self.sources, self.evidence = {}, {}, {}
        self.assets, self.errors = [], []

    def sha(self, path):
        if path not in self.hashes:
            self.hashes[path] = hashlib.sha256(path.read_bytes()).hexdigest()
        return self.hashes[path]

    def read(self, path):
        require(not path.is_symlink(), "symlinked JSON")
        if path not in self.json_cache:
            self.json_cache[path] = json.loads(path.read_text(encoding="utf-8"))
        return self.json_cache[path]

    def ref(self, record):
        require(isinstance(record, dict), "artifact reference must be an object")
        package = self.packages.get(record.get("package_id"))
        require(package is not None, "unknown reference package")
        relative = record.get("file")
        path = confined(package["root"], relative)
        expected = package["files"].get(relative)
        require(expected is not None and self.sha(path) == expected, "artifact hash mismatch: " + relative)
        fragment = record.get("fragment")
        require(fragment is None or isinstance(fragment, str) and re.fullmatch(r"[A-Za-z0-9_.:-]+", fragment), "invalid preview fragment")
        return path

    def record(self, ref):
        data = self.read(self.ref(ref))
        collection = data.get(ref.get("collection")) if isinstance(data, dict) else None
        require(isinstance(collection, list), "unknown record collection")
        found = [r for r in collection if isinstance(r, dict) and r.get("id") == ref.get("record_id")]
        require(len(found) == 1, "missing or duplicate referenced record")
        return found[0]

    def load(self):
        try:
            require(self.root.is_dir() and not self.root.is_symlink(), "library directory missing or symlinked")
            p = self.read(self.root / "provenance.json")
            require(isinstance(p, dict), "provenance object required")
            require(p.get("format") == "design-library/1", "unsupported library format")
            for key, package in rows(p.get("packages"), "packages").items():
                relative = package.get("root"); text(relative, "package root")
                require(not Path(relative).is_absolute(), "package root must be library-relative")
                root = self.root / relative
                require(root.is_dir() and not root.is_symlink(), "package directory missing or symlinked")
                manifest = confined(root, package.get("manifest"))
                require(self.sha(manifest) == package.get("manifest_sha256"), "package manifest hash mismatch")
                manifest_data = self.read(manifest)
                require(isinstance(manifest_data, dict), "manifest object required")
                files = manifest_data.get("files")
                require(isinstance(files, list) and all(isinstance(f, dict) for f in files), "manifest file list required")
                paths = [f.get("path") for f in files]
                strings(paths, "manifest paths")
                require(all(isinstance(f.get("sha256"), str) and re.fullmatch(r"[0-9a-f]{64}", f["sha256"]) for f in files), "invalid manifest hash")
                self.packages[key] = {"root": root, "files": {f["path"]: f["sha256"] for f in files}}
            require(bool(self.packages), "at least one pinned package required")
            for ref in p.get("licenses", []):self.ref(ref)
            authors = rows(p.get("authors"), "authors")
            for author in authors.values():text(author.get("name"), "author name")
            self.sources = rows(p.get("sources"), "sources")
            for source in self.sources.values():
                strings(source.get("author_ids"), "source authors", empty=True)
                require(all(i in authors for i in source["author_ids"]), "unknown source author")
                text(source.get("rights"), "source rights; unknown stays explicit")
                if "record_id" in source["ref"]:
                    self.record(source["ref"])
                else:
                    self.ref(source["ref"])
            self.evidence = rows(p.get("evidence"), "evidence")
            for evidence in self.evidence.values():
                require(evidence.get("source_id") in self.sources, "unknown evidence source")
                require(evidence.get("status") in STATUSES, "unknown evidence status")
                if evidence["status"] == "unknown":require("value" in evidence and evidence["value"] is None, "unknown evidence needs explicit null")
                else:text(evidence.get("value"), "evidence value")
                text(evidence.get("method"), "evidence method")
                self.ref(evidence["ref"])
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.errors.append("provenance: " + str(error))
            return self
        directory = self.root / "assets"
        require_safe = directory.is_dir() and not directory.is_symlink()
        if not require_safe:
            self.errors.append("assets directory missing or symlinked")
            return self
        seen = set()
        for folder in sorted(directory.iterdir()):
            if folder.name == ".DS_Store":continue
            try:
                require(folder.is_dir() and not folder.is_symlink(), "asset directory required")
                asset = self.read(folder / "asset.json")
                require(isinstance(asset, dict), "asset object required")
                aid = asset.get("id")
                require(isinstance(aid, str) and IDENTIFIER.fullmatch(aid) and aid == folder.name, "asset ID must match directory")
                require(aid not in seen, "duplicate asset ID"); seen.add(aid)
                require(not {"author", "authors", "creator"}.intersection(asset), "authors belong in provenance")
                for key in ["name", "what"]:text(asset.get(key), key)
                strings(asset.get("scenes"), "scenes")
                require(all(s in SCENES for s in asset["scenes"]), "unknown scene")
                if "motion_usage" in asset:
                    strings(asset["motion_usage"], "motion_usage")
                    require("motion" in asset["scenes"], "motion_usage requires the motion scene")
                    require(all(v in {"ux", "video"} for v in asset["motion_usage"]), "unknown motion usage")
                strings(asset.get("when"), "when"); strings(asset.get("avoid"), "avoid", empty=True)
                how = asset.get("how"); require(isinstance(how, dict), "how object required")
                strings(how.get("steps"), "how.steps"); text(how.get("export"), "how.export")
                for key in ["guide", "implementation", "styles"]:self.ref(how[key])
                for ref in how.get("dependencies", []):self.ref(ref)
                self.ref(asset["preview"]); self.ref(asset["acceptance"])
                history = asset.get("acceptance_history", [])
                require(isinstance(history, list), "acceptance_history must be a reference list")
                for previous in history:self.ref(previous)
                strings(asset.get("sources"), "sources")
                require(all(s in self.sources for s in asset["sources"]), "unknown asset source")
                effects = asset.get("effects")
                require(isinstance(effects, list) and bool(effects), "effects required")
                for effect in effects:
                    require(isinstance(effect, dict) and effect.get("status") in STATUSES, "invalid effect status")
                    if "claim_kind" in effect:
                        require(isinstance(effect["claim_kind"], str) and effect["claim_kind"] in {"technical", "design", "effect"}, "invalid effect claim_kind")
                    if effect["status"] == "unknown":require("value" in effect and effect["value"] is None, "unknown effect needs explicit null")
                    else:text(effect.get("value"), "effect value")
                    strings(effect.get("evidence_ids"), "effect evidence", empty=effect["status"] in {"unknown", "proposed"})
                    refs = effect["evidence_ids"]
                    require(all(e in self.evidence for e in refs), "unknown effect evidence")
                    if effect["status"] == "observed":
                        require(all(self.evidence[e]["status"] == "observed" for e in refs), "observed effect cannot upgrade non-observed evidence")
                rules = asset.get("rules")
                require(isinstance(rules, list), "rules list required")
                linked = []
                for ref in rules:
                    rule = self.record(ref)
                    require(rule.get("owner") == ref.get("owner"), "rule owner mismatch")
                    linked.append((ref.get("package_id"), ref.get("file"), ref.get("collection"), ref.get("record_id")))
                require(len(linked) == len(set(linked)), "duplicate rule reference")
                self.assets.append(asset)
            except (OSError, ValueError, KeyError, TypeError) as error:
                self.errors.append(folder.name + ": " + str(error))
        if not self.assets and not self.errors:self.errors.append("library has no assets")
        return self

    def link(self, ref):
        relative = os.path.relpath(self.ref(ref), self.root).replace(os.sep, "/")
        return quote(relative, safe="/") + ("#" + ref["fragment"] if ref.get("fragment") else "")

    def render(self):
        def safe(value):return html.escape(str(value), quote=False).replace("|", "\\|").replace("\n", " ").replace("[", "\\[").replace("]", "\\]")
        body = ["# 设计资产目录", "", "按需浏览，再决定引用、改造或继续原创。资产库不是原创设计的前置条件。",
                "入库不更新验收结论；效果保留原证据状态，实际验收范围见各项绑定记录。", "",
                "| 资产 | 什么时候用 | 用什么 | 怎么用 | 有什么效果 |", "| --- | --- | --- | --- | --- |"]
        for asset in self.assets:
            effect = asset["effects"][0]
            usage = " / ".join("UX Motion" if v == "ux" else "Video Motion" for v in asset.get("motion_usage", []))
            label = "[" + safe(asset["name"]) + "](assets/" + asset["id"] + "/asset.json)" + (" · " + usage if usage else "")
            body.append("| " + " | ".join([label,
                safe(asset["when"][0]), safe(asset["what"]), "[API](" + self.link(asset["how"]["guide"]) + ") · [预览](" + self.link(asset["preview"]) + ")",
                safe(effect["value"] if effect["value"] is not None else "未知") + " · " + effect["status"] +
                (" · " + {"technical":"技术事实", "design":"设计判断", "effect":"使用效果"}[effect["claim_kind"]] if "claim_kind" in effect else "")]) + " |")
        body += ["", "步骤、依赖、规则、使用边界和验收引用见各资产记录；作者与许可见[来源元数据](provenance.json)。",
                 "预览使用绑定版本的现有 HTML，通过获准的本地静态服务器运行。目录由资产记录生成，不直接编辑。"]
        return "\n".join(body) + "\n"


def run(operation, root):
    library = Library(root).load()
    if not library.errors:
        expected = library.render()
        target = library.root / "catalog.md"
        if operation == "build":
            require(not target.is_symlink(), "refuse symlinked catalog")
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=library.root, delete=False) as f:
                    temporary = Path(f.name); f.write(expected)
                os.replace(temporary, target)
            finally:
                if temporary is not None:temporary.unlink(missing_ok=True)
        elif target.is_symlink() or not target.is_file() or target.read_bytes() != expected.encode("utf-8"):
            library.errors.append("catalog.md missing or drifted; build after reviewing asset changes")
    return {"valid": not library.errors, "operation": operation, "assets": len(library.assets), "errors": library.errors,
            "meaning": "Checks declared metadata, pinned local references and catalog freshness; not design quality, evidence truth or new acceptance."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["build", "check"])
    parser.add_argument("--library", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = run(args.operation, args.library)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["valid"] else 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"valid": False, "error": str(error)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main())
