#!/usr/bin/env python3
# version: 0.14.0
# author: harry.ran
"""Integration tests use throwaway repositories with no remote or user configuration."""
import json
import os
import re
import shutil
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts/install-to-project.sh"
CLI = ROOT / "sdd.sh"


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.repo = self.base / "项目 [1].x+ with space"
        self.repo.mkdir()
        self.env = dict(HOME=str(self.base), PATH=os.environ["PATH"], GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, LC_ALL="C", GIT_TERMINAL_PROMPT="0")
        self.call("git", "init", "-q", "-b", "master")
        # The worktree helper also creates commits via git merge.
        self.call("git", "config", "--local", "user.useConfigOnly", "true")
        self.call("git", "config", "--local", "user.name", "Fixture")
        self.call("git", "config", "--local", "user.email", "fixture@example.invalid")
        self.conf = self.repo / ".sdd/worktree.conf"
        self.shared = self.repo / ".agents/skills/wuxi-sdd-shared"
        self.tool = self.shared / "scripts/sdd-worktree.sh"

    def call(self, *args, ok=True, cwd=None, code=None):
        proc = subprocess.run(args, cwd=cwd or self.repo, env=self.env, timeout=30,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        if code is None:
            self.assertEqual(proc.returncode == 0, ok, (args, proc.stdout))
        else:
            self.assertEqual(proc.returncode, code, (args, proc.stdout))
        return proc.stdout

    def install(self, *args, **kwargs):
        return self.call("bash", INSTALL, self.repo, "--with-skills", *args, **kwargs)

    def baseline(self):
        self.install()
        with (self.repo / ".gitignore").open("a") as f:
            f.write("local/\n")
        self.call("git", "add", ".")
        self.call("git", "commit", "-qm", "Isolated test fixture")

    def test_cli_fresh_install_and_worktree(self):
        self.env["LC_ALL"] = "C.UTF-8"
        self.call("git", "commit", "--allow-empty", "-qm", "Existing project")
        self.assertIn(".sdd/", self.call("bash", CLI, "doctor", code=1))
        self.assertIn("wuxi-sdd-sketch", self.call("bash", CLI, "init", "--dry-run"))
        self.call("bash", CLI, "init", "--unknown", ok=False)
        self.assertFalse((self.repo/".agents").exists())
        self.assertFalse((self.repo/".sdd").exists())
        self.assertFalse((self.repo/".gitignore").exists())
        summary = self.call("bash", CLI, "init")
        self.assertIn("16 project skills", summary)
        self.assertRegex(summary, r"master lacks \d+ files")
        self.assertIn("Installed here", summary)
        self.assertIn("纳入 master。", summary)
        self.assertLess(len(summary.splitlines()), 10)
        self.assertEqual(sorted(p.name for p in (self.repo/".sdd").iterdir()),
                         ["agent-routing.yaml", "worktree.conf"])
        self.assertEqual(self.call("git", "diff", "--cached", "--name-only"), "")
        self.assertIn("master lacks", self.call("bash", CLI, "doctor", code=2))
        self.baseline()
        self.assertIn("match master", self.call("bash", CLI, "doctor"))
        self.assertIn("match master", self.call("bash", CLI, "init"))
        self.assertEqual(self.call("git", "status", "--porcelain"), "")
        self.call(self.tool, "create", "check-in")
        wt = self.repo/".worktrees/check-in"
        self.assertIn("match master", self.call("bash", CLI, "doctor", cwd=wt))

    def test_doctor_counts_only_missing_files(self):
        self.baseline()
        path = ".agents/skills/wuxi-sdd-shared/LICENSE"
        self.call("git", "rm", "--cached", path)
        self.call("git", "commit", "-qm", "Omit one installed file")
        self.assertIn("master lacks " + path, self.call("bash", CLI, "doctor", code=2))

    def test_doctor_rejects_incomplete_project(self):
        self.baseline()
        skill = self.repo/".agents/skills/wuxi-sdd-verify/SKILL.md"
        skill.unlink()
        self.assertIn("wuxi-sdd-verify", self.call("bash", CLI, "doctor", ok=False))
        self.assertFalse(skill.exists())
        self.tool.chmod(0o644)
        self.call("bash", CLI, "init")
        self.assertTrue(os.access(self.tool, os.X_OK))
        self.conf.write_text('SDD_BASE_BRANCH="missing"\n')
        self.assertIn("missing", self.call("bash", CLI, "doctor", ok=False))
        self.conf.write_text('SDD_BASE_BRANCH="master"\n')
        self.assertIn("differs", self.call("bash", CLI, "doctor", code=2))
        (self.repo/".gitignore").unlink()
        self.assertIn(".gitignore", self.call("bash", CLI, "doctor", ok=False))
        self.assertFalse((self.repo/".gitignore").exists())

    def test_install_and_backup(self):
        preview = self.install("--dry-run")
        for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            self.assertIn(".agents/skills/wuxi-sdd-shared/"+name, preview)
        self.assertFalse(self.conf.parent.exists())
        self.assertIn("无匹配", self.install())
        self.assert_notices()
        self.assertEqual(sorted(p.name for p in (self.repo/".sdd").iterdir()),
                         ["agent-routing.yaml", "worktree.conf"])
        names = json.loads((ROOT/"plugin.json").read_text())["skills"]
        self.assertEqual(len(names), 16)
        for name in names:
            self.assertEqual((ROOT/"skills"/name/"SKILL.md").read_bytes(),
                             (self.repo/".agents/skills"/name/"SKILL.md").read_bytes())
            header = (self.repo/".agents/skills"/name/"SKILL.md").read_text().split("\n---\n", 1)[0]
            self.assertIn("license: MIT", header.splitlines())
        routing = self.repo/".sdd/agent-routing.yaml"
        for p in (self.conf, routing):
            p.write_text("# mine\n")
        self.tool.write_text("local changes")
        self.install()
        self.assertEqual(self.conf.read_text(), routing.read_text())
        self.assertEqual(routing.read_text(), "# mine\n")
        self.assertEqual((self.repo/".gitignore").read_text().count(".worktrees/"), 1)
        saved = list((self.repo/".git").glob("wuxi-sdd-backup.*/.agents/skills/wuxi-sdd-shared/scripts/sdd-worktree.sh"))
        self.assertEqual(saved[0].read_text(), "local changes")
        self.assertEqual(self.tool.read_bytes(),
                         (ROOT/"skills/wuxi-sdd-shared/scripts/sdd-worktree.sh").read_bytes())

    def assert_notices(self, base=None):
        target = base or self.shared
        for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            self.assertEqual((target/name).read_bytes(), (ROOT/name).read_bytes())
        self.assertIn("Copyright GitHub, Inc.", (ROOT/"THIRD_PARTY_NOTICES.md").read_text())
        self.assertIn("Copyright (c) 2026 harry.ran", (ROOT/"LICENSE").read_text())

    def test_public_tree_whitelist(self):
        allowed_dots = {
            ".gitignore",
            ".claude-plugin/plugin.json",
            ".codex-plugin/plugin.json",
            ".cursor-plugin/plugin.json",
        }
        allowed_root = {
            ".gitignore", "CONTRIBUTING.md", "LICENSE", "PRIVACY.md",
            "README.md", "README.zh-CN.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
            "guide.md", "guide.zh-CN.md", "plugin.json", "sdd.sh",
        }
        allowed_dirs = {
            ".claude-plugin", ".codex-plugin", ".cursor-plugin", ".github",
            "adapters", "examples", "images", "rules", "scripts", "skills", "tests",
        }
        allowed_suffixes = {
            ".example", ".gif", ".json", ".md", ".py", ".sh",
            ".sha256", ".svg", ".txt", ".yaml", ".yml",
        }
        if (ROOT / ".git").exists():
            raw = subprocess.check_output(
                ["git", "-c", "core.quotepath=false", "-C", str(ROOT), "ls-files", "-z"]
            ).decode("utf-8")
            paths = [p for p in raw.split("\0") if p]
        else:
            paths = [
                p.relative_to(ROOT).as_posix()
                for p in ROOT.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts and p.suffix not in {".pyc", ".pyo"}
            ]
        self.assertTrue(paths)
        for path in paths:
            parts = PurePosixPath(path).parts
            if any(part.startswith(".") for part in parts):
                valid_dot = path in allowed_dots or (
                    len(parts) == 3 and parts[:2] == (".github", "workflows")
                    and not parts[2].startswith(".")
                    and PurePosixPath(path).suffix in {".yaml", ".yml"}
                )
                self.assertTrue(valid_dot, f"unapproved dot path: {path}")
            if len(parts) == 1:
                self.assertIn(path, allowed_root, path)
            else:
                self.assertIn(parts[0], allowed_dirs, path)
            suffix = PurePosixPath(path).suffix
            if parts[-1] not in {".gitignore", "LICENSE"}:
                self.assertIn(suffix, allowed_suffixes, path)
            if suffix == ".json":
                self.assertEqual(parts[-1], "plugin.json", path)
            self.assertNotEqual(parts[-1], "PREVIEW.txt", path)

    def test_protocol_only_notices_and_update(self):
        self.call("bash", INSTALL, self.repo)
        self.assertFalse((self.repo/".agents").exists())
        self.assertEqual(sorted(p.name for p in (self.repo/".sdd").iterdir()),
                         ["agent-routing.yaml", "worktree.conf"])
        self.call("bash", INSTALL, self.repo, "--standalone")
        self.assertTrue((self.repo/".sdd/templates/workitem/spec.md").is_file())
        self.assertFalse((self.repo/".sdd/sdd-plugin.json").exists())
        self.assertFalse((self.repo/".sdd/rules-AGENTS.md").exists())
        self.assert_notices(self.repo/".sdd")
        names = ("LICENSE", "THIRD_PARTY_NOTICES.md")
        for name in names:
            (self.repo/".sdd"/name).write_text("previous "+name)
        self.call("bash", INSTALL, self.repo, "--standalone")
        self.assert_notices(self.repo/".sdd")
        self.call("bash", INSTALL, self.repo, "--standalone")
        backups = list((self.repo/".git").glob("wuxi-sdd-backup.*"))
        self.assertEqual(len(backups), 1)
        for name in names:
            self.assertEqual((backups[0]/".sdd"/name).read_text(), "previous "+name)

    def test_prune_preserves_standalone_customizations_and_unknown_files(self):
        self.call("bash", INSTALL, self.repo, "--standalone")
        root = self.repo/".sdd"
        for extra in ("sdd-plugin.json", "rules-AGENTS.md", "skills-INDEX.md",
                      "adapters-cursor-AGENTS.md", "adapters-claude-CLAUDE.md", "adapters-antigravity-GEMINI.md",
                      "constitution.md", "custom-note.md", "templates/workitem/tasks.md"):
            (root/extra).write_text("team " + extra)
        self.conf.write_text('SDD_BASE_BRANCH="main"\n')
        def snapshot():
            return {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
        before = snapshot()
        for args in ((), ("--prune-legacy", "--dry-run"), ("--prune-legacy",)):
            output = self.install(*args)
            self.assertIn("WARN", output)
            self.assertNotIn("清理旧版副本", output)
            self.assertEqual(snapshot(), before)
        self.assertFalse(list((self.repo/".git").glob("wuxi-sdd-backup.*")))

    def test_template_commands_in_project_global_and_standalone_worktrees(self):
        self.baseline()
        rel = Path("scripts/sdd-resolve.sh")
        shared = Path(".agents/skills/wuxi-sdd-shared")
        tool = self.shared/rel
        self.assertTrue(os.access(tool, os.X_OK))
        self.call(tool, "worktree", "create", "task")
        wt = self.repo/".worktrees/task"
        prompts = ["wuxi-sdd-implement/SKILL.md", "wuxi-sdd-shared/templates/workitem/tasks.md",
                   "wuxi-sdd-shared/templates/workitem/subagent-prompt.md"]
        commands = []
        for path in prompts:
            body = (wt/".agents/skills"/path).read_text()
            match = re.search(r'`("[^"`]*sdd-resolve.sh[^"`]*" worktree check[^`]*)`', body)
            self.assertIsNotNone(match, path)
            commands.append(match[1].replace("{feature-slug}", "task"))
        def check_commands():
            for command in commands:
                self.assertIn("OK", self.call("bash", "-c", command, cwd=wt))
                self.assertIn("FAIL", self.call("bash", "-c", command, ok=False))
        check_commands()
        # Use a clean child shell with no project skills or implicit PATH additions.
        global_dir = self.base/shared
        shutil.copytree(self.shared, global_dir)
        shutil.rmtree(wt/shared)
        self.env["SDD_RESOLVE"] = str(global_dir/rel)
        check_commands()
        self.call("bash", INSTALL, wt, "--standalone")
        self.env["SDD_RESOLVE"] = ".sdd/scripts/sdd-resolve.sh"
        # The main checkout has no standalone installation, so only check this worktree.
        for command in commands:
            self.assertIn("OK", self.call("bash", "-c", command, cwd=wt))
        (wt/".sdd/scripts/sdd-worktree.sh").write_text("#!/bin/sh\ntouch ran\n")
        self.assertIn("SDD_TRUST_PROJECT_SCRIPT", self.call("bash", "-c", commands[-1], cwd=wt, ok=False))
        self.assertFalse((wt/"ran").exists())

    def test_resolver_uses_current_worktree_and_blocks_stale_scripts(self):
        self.baseline()
        tool = self.shared/"scripts/sdd-resolve.sh"
        self.call(tool, "worktree", "create", "probe")
        wt = self.repo/".worktrees/probe"
        rel = "templates/workitem/tasks.md"
        override = wt/".sdd"/rel
        override.parent.mkdir(parents=True)
        override.write_text("project convention")
        self.assertEqual(self.call(tool, "path", rel).strip(), str(self.shared/rel))
        self.assertEqual(self.call(tool, "path", rel, cwd=override.parent).strip(), str(override))
        for bad in ("../outside", "templates/../worktree.conf", "templates//bad", "/etc/passwd"):
            self.call(tool, "path", bad, cwd=wt, ok=False)
        override.unlink()
        override.symlink_to(self.base/"outside")
        self.call(tool, "path", rel, cwd=wt, ok=False)
        script = wt/".sdd/scripts/sdd-worktree.sh"
        script.parent.mkdir()
        script.write_text("#!/bin/sh\n# version: 0.10.1\ntouch ran\n")
        script.chmod(0o755)
        self.assertIn("0.10.1", self.call(tool, "worktree", "status", cwd=wt, ok=False))
        self.assertFalse((wt/"ran").exists())
        script.write_text("#!/bin/sh\necho custom-\"$1\"\n")
        self.assertIn("SDD_TRUST_PROJECT_SCRIPT", self.call(tool, "worktree", "status", cwd=wt, ok=False))
        self.env["SDD_TRUST_PROJECT_SCRIPT"] = "1"
        self.assertEqual(self.call(tool, "worktree", "status", cwd=wt).strip(), "custom-status")

    def test_upgrade_from_install_without_notices(self):
        self.install()
        self.env["LC_ALL"] = "C.UTF-8"
        for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            (self.shared/name).unlink()
        skill = self.repo/".agents/skills/wuxi-sdd-loop/SKILL.md"
        old = skill.read_text().replace("license: MIT\n", "")
        skill.write_text(old)
        self.assertIn("更新前备份", self.install())
        self.assert_notices()
        self.assertIn("license: MIT", skill.read_text().splitlines())
        saved = list((self.repo/".git").glob("wuxi-sdd-backup.*/.agents/skills/wuxi-sdd-loop/SKILL.md"))
        self.assertEqual(saved[0].read_text(), old)
        self.call(self.tool, "status")

    def test_notice_symlink_blocks_all_writes(self):
        self.shared.mkdir(parents=True)
        sentinel = self.base/"sentinel"
        sentinel.write_text("mine")
        (self.shared/"THIRD_PARTY_NOTICES.md").symlink_to(sentinel)
        self.assertIn("软链接", self.install(ok=False))
        self.assertEqual(sentinel.read_text(), "mine")
        self.assertFalse((self.shared/"LICENSE").exists())
        self.assertFalse((self.repo/".sdd").exists())

    def test_scan_error(self):
        stub = self.base / "rg"
        stub.write_text("#!/bin/sh\nexit 2\n")
        stub.chmod(0o755)
        self.env["PATH"] = str(self.base) + os.pathsep + self.env["PATH"]
        self.assertIn("扫描失败", self.install(ok=False))

    def test_symlink_target(self):
        (self.repo/".sdd").symlink_to(self.base, target_is_directory=True)
        self.install(ok=False)
        self.assertFalse((self.repo/".agents").exists())

    def test_config_and_names(self):
        self.install()
        for bad in ("UNKNOWN=abc", "SDD_BASE_BRANCH=$(echo main)", "SDD_WORKTREE_DIR=../bad",
                    "SDD_WORKTREE_SYNC=../bad", "SDD_WORKTREE_SYNC=.env", "SDD_WORKTREE_SYNC_MODE=move"):
            self.conf.write_text(bad)
            self.call(self.tool, "status", ok=False)
        self.conf.write_text("SDD_BASE_BRANCH='main' # data\n")
        self.call(self.tool, "status")
        for cmd in ("check", "sync", "merge", "remove", "rebase", "create", "adopt"):
            self.assertIn("无效 slug", self.call(self.tool, cmd, "../bad", ok=False))

    def test_default_base_branch(self):
        self.baseline()
        self.assertIn('SDD_BASE_BRANCH="master"', self.conf.read_text().splitlines())
        meta = self.shared/"templates/workitem/meta.yaml"
        self.assertIn('base_branch: "master"', meta.read_text())
        self.assertNotIn("未找到本地 master", self.install("--dry-run"))
        self.call("git", "switch", "-q", "-c", "topic")
        self.assertIn('base_branch: "master"', self.call(self.tool, "create", "default"))
        wt = self.repo/".worktrees/default"
        self.assertTrue((wt/".agents/skills/wuxi-sdd-shared/scripts/sdd-worktree.sh").is_file())
        self.assertTrue((wt/".agents/skills/wuxi-sdd-sketch/SKILL.md").is_file())
        self.conf.write_text("# no base configured\n")
        self.assertIn('base_branch: "master"', self.call(self.tool, "create", "unset"))
        self.conf.write_text('SDD_BASE_BRANCH=""\n')
        self.assertIn('base_branch: "topic"', self.call(self.tool, "create", "current"))
        self.call("git", "switch", "-q", "--detach")
        self.assertIn('base_branch: "master"', self.call(self.tool, "create", "detached"))

    def test_custom_base_survives_update(self):
        self.call("git", "commit", "--allow-empty", "-qm", "Existing project")
        self.call("git", "branch", "-m", "main")
        self.assertIn("未找到本地 master", self.install("--dry-run"))
        self.assertIn("未找到本地 master", self.install())
        self.assertIn("基线分支不存在：master", self.call(self.tool, "create", "missing", ok=False))
        self.conf.write_text('SDD_BASE_BRANCH="main"\n')
        self.baseline()
        self.assertEqual(self.conf.read_text(), 'SDD_BASE_BRANCH="main"\n')
        self.assertIn('base_branch: "main"', self.call(self.tool, "create", "custom"))

    def test_worktrees(self):
        self.baseline()
        (self.repo/"local").mkdir()
        (self.repo/"local/theme.json").write_text("{}")
        self.conf.write_text('SDD_WORKTREE_SYNC="local/theme.json"\n')
        self.call(self.tool, "create", "a.b")
        wt = self.repo/".worktrees/a.b"
        self.assertTrue((wt/"local/theme.json").is_symlink())
        self.assertEqual((wt/"local/theme.json").read_text(), "{}")
        self.call(self.tool, "check", "a.b", cwd=wt)
        self.call(self.tool, "sync", "a.b")
        self.call(self.tool, "create", "outside", "--dir", "@sibling/trees")
        other = self.base/"trees/outside"
        self.assertFalse((other/"local/theme.json").is_symlink())
        self.assertEqual((other/"local/theme.json").read_text(), "{}")
        self.call(self.tool, "adopt", "outside", cwd=other)
        self.assertIn("忽略文件", self.call(self.tool, "remove", "a.b", ok=False))
        (wt/"stage").write_text("kept")
        self.call("git", "add", "stage", cwd=wt)
        self.call(self.tool, "adopt", "outside", "--migrate-from", wt, cwd=other, ok=False)
        self.assertEqual(self.call("git", "show", ":stage", cwd=wt), "kept")
        self.call(self.tool, "remove", "outside", "--force", ok=False)
        self.assertTrue(other.exists())
        self.call(self.tool, "remove", "a.b", ok=False)
        (other/"local/theme.json").unlink()
        (other/"local").rmdir()
        (other/"local").symlink_to(self.base, target_is_directory=True)
        self.call(self.tool, "sync", "outside", ok=False)
        self.assertFalse((self.base/"theme.json").exists())

    def test_dir_policy_before_creation(self):
        self.baseline()
        (self.base/"link").symlink_to(self.repo, target_is_directory=True)
        for directory in ("", str(self.base/"abs"), "../outside", "@home/../outside",
                          "@other/x", "@home/link/sub", "@sibling/link", ".git/sub",
                          "@sibling/.GiT/sub", ".worktrees/.git/sub"):
            with self.subTest(directory=directory):
                self.call(self.tool, "create", "blocked", "--dir", directory, ok=False)
                self.assertNotIn("blocked", self.call("git", "worktree", "list"))
        self.assertFalse((self.repo/"sub").exists())
        self.assertFalse((self.base/"abs").exists())
        self.assertFalse((self.base/".GiT").exists())
        self.assertFalse((self.repo/".worktrees/.git").exists())
        for slug, directory, result in [
            ("local-dir", ".worktrees/custom", self.repo/".worktrees/custom"),
            ("sibling", "@sibling/builds", self.base/"builds"),
            ("home", "@home/home builds", self.base/"home builds"),
        ]:
            self.call(self.tool, "create", slug, "--dir", directory)
            self.assertTrue((result/slug/".git").is_file())

    def test_sensitive_sync_components(self):
        self.baseline()
        self.call(self.tool, "create", "external", "--dir", "@sibling/builds")
        for name in ("secrets/db.json", "nested/Credentials/app.json", ".ssh/config",
                     "local/.aws/config", "local/token/a.txt", "auth/app.p8",
                     "a.JKS", "client.keystore", "demo.kdbx"):
            with self.subTest(name=name):
                self.conf.write_text(f'SDD_WORKTREE_SYNC="local/theme.json {name}"\n')
                self.assertIn("敏感文件", self.call(self.tool, "sync", "external", ok=False))
                self.assertFalse((self.base/"builds/external"/name).exists())

    def test_status_uses_literal_paths_and_preserves_unregistered(self):
        self.baseline()
        self.call(self.tool, "create", "ordinary")
        path = self.repo/".worktrees/unregistered"
        path.mkdir()
        status = self.call(self.tool, "status")
        self.assertEqual(status.count(".worktrees/ordinary"), 1)
        self.assertEqual(status.count("孤儿目录"), 1)
        self.assertIn("unregistered", status)
        self.assertNotIn("rm -rf", status)
        self.assertTrue(path.is_dir())

    def test_retention_after_merge(self):
        self.baseline()
        self.call(self.tool, "create", "protected")
        local = self.repo/".worktrees/protected/local"
        local.mkdir()
        (local/"state").write_text("mine")
        self.call(self.tool, "merge", "protected", "--strategy", "ff")
        self.assertEqual((local/"state").read_text(), "mine")
        self.assertNotIn("孤儿目录", self.call(self.tool, "status"))

    def test_external_worktree_survives_merge(self):
        self.baseline()
        self.call(self.tool, "create", "host", "--dir", "@sibling/owned")
        self.assertIn("保留外部", self.call(self.tool, "merge", "host", "--strategy", "ff"))
        self.assertTrue((self.base/"owned/host/.git").is_file())
        self.assertIn("feat/host", self.call("git", "worktree", "list"))

    def test_routing_override_examples(self):
        protocol = (ROOT/"skills/wuxi-sdd-shared/protocol/AGENT_ROUTING.md").read_text()
        example = (ROOT/"skills/wuxi-sdd-shared/templates/agent-routing.yaml.example").read_text()
        self.assertIn("wuxi-sdd-<name>:", protocol)
        names = json.loads((ROOT/"plugin.json").read_text())["skills"]
        keys = re.findall(r"^# ((?:wuxi-)?sdd-[a-z-]+):", example, re.M)
        self.assertTrue(keys)
        for key in keys:
            self.assertIn(key, names)

    def test_reproduction_template_and_handoff(self):
        self.install()
        rel = "templates/workitem/reproduction.md"
        resolver = self.shared/"scripts/sdd-resolve.sh"
        path = Path(self.call(resolver, "path", rel).strip())
        self.assertEqual(path, self.shared/rel)
        template = path.read_text()
        for field in ("首次现场", "触发前状态", "命中次数 / 尝试次数", "未尝试",
                      "本次未复现", "尚待排查", "相邻场景回归"):
            self.assertIn(field, template)
        self.assertNotRegex(template, r"EVID-\d+")
        for stage in ("sketch", "specify", "loop", "implement", "verify"):
            body = (self.shared.parent/f"wuxi-sdd-{stage}/SKILL.md").read_text()
            self.assertIn(rel, body)
        loop = (self.shared.parent/"wuxi-sdd-loop/SKILL.md").read_text()
        self.assertIn("用户转述不分配 EVID", loop)
        self.assertIn("不进入 Phase B", loop)
        verify = (self.shared.parent/"wuxi-sdd-verify/SKILL.md").read_text()
        self.assertIn("本次未复现不能单独证明修复", verify)
        self.assertFalse((self.repo/"workitems").exists())

    def test_read_only_triage_precedes_workspace_setup(self):
        self.install()
        loop = (self.shared.parent/"wuxi-sdd-loop/SKILL.md").read_text()
        entry = loop.index("### 先判断是否仅做 A2 纯只读排查")
        setup = loop.index("0. **工作区隔离")
        self.assertLess(entry, setup)
        for rule in ("跳过工作区创建、接管和检查", "不初始化或同步 Wiki", "不固化 `inputs/`",
                     "不写工作项、不提交", "从 Phase A 第 0 步开始", "正式验收需重新取证"):
            self.assertIn(rule, loop[entry:setup])
        gates = loop.split("## 质量门禁", 1)[1]
        self.assertIn("进入 Phase A 后，未过工作区检查", gates)
        self.assertIn("纯只读排查不生成文件", gates)
        self.assertIn("stop before Phase A", (self.shared/"protocol/SDD_PROTOCOL.md").read_text())

    def test_performance_is_conditional(self):
        self.install()
        tool = self.shared/"scripts/sdd-resolve.sh"
        for rel in ("protocol/PERFORMANCE.md", "templates/workitem/performance.md",
                    "templates/workitem/summarize.py.example"):
            self.assertEqual(self.call(tool, "path", rel).strip(), str(self.shared/rel))
        self.assertFalse((self.repo/"workitems").exists())
        for stage in ("sketch", "specify", "plan", "tasks", "analyze", "implement", "review", "loop", "verify", "wiki"):
            self.assertIn("protocol/PERFORMANCE.md",
                          (self.shared.parent/f"wuxi-sdd-{stage}/SKILL.md").read_text())
        perf_protocol = (self.shared/"protocol/PERFORMANCE.md").read_text()
        for term in ("仅当前活动工作项", "补测按组追加", "当前工作项内另开实验组",
                     "工作项合回或关单后", "后续优化或重新验证另开工作项",
                     "新工作项只引用历史报告", "敏感信息优先清理", "不能跨组",
                     "单版复测", "模拟点击", "不混入配对复算 CSV"):
            self.assertIn(term, perf_protocol)
        self.assertNotIn("新口径验证一律另开工作项", perf_protocol)
        self.assertIn("git checkout", perf_protocol)
        self.assertIn("git stash", perf_protocol)
        verify = (self.shared.parent/"wuxi-sdd-verify/SKILL.md").read_text()
        self.assertIn("或产出性能复盘时触发", verify)
        loop = (self.shared.parent/"wuxi-sdd-loop/SKILL.md").read_text()
        self.assertIn("产出性能复盘", loop)
        wiki = (self.shared.parent/"wuxi-sdd-wiki/SKILL.md").read_text()
        self.assertIn("保留历史入口", wiki)
        self.assertIn("性能专题索引页", wiki)
        self.assertIn("轻量冷启动", wiki)
        self.assertIn("evidence/README.md", wiki)
        self.assertIn("evidence/reproduction.md", wiki)
        templates = self.shared/"templates/workitem"
        self.assertNotIn("performance", (templates/"meta.yaml").read_text())
        for name in ("plan", "tasks", "verify", "verify-log"):
            self.assertNotIn("| performance |", (templates/f"{name}.md").read_text())
        protocol = (self.shared/"protocol/SDD_PROTOCOL.md").read_text()
        self.assertIn("Performance-sensitive path | Baseline and post-change measurement", protocol)
        self.assertIn("protocol/PERFORMANCE.md", protocol)

    def test_isolated_baseline_is_only_a_control(self):
        self.install()
        perf = (self.shared/"protocol/PERFORMANCE.md").read_text()
        for term in ("临时只读 worktree", "隔离基线仅作对照", "提交号", "产物标识", "不能代替最终构建"):
            self.assertIn(term, perf)
        protocol = (self.shared/"protocol/SDD_PROTOCOL.md").read_text()
        self.assertIn("Remeasure it alongside the final build", protocol)
        for stage in ("verify", "loop"):
            body = (self.shared.parent/f"wuxi-sdd-{stage}/SKILL.md").read_text()
            self.assertIn("性能基线服务", body)
            self.assertRegex(body, r"最终服务必须由(本|当前) worktree 构建")
        verify = (self.shared.parent/"wuxi-sdd-verify/SKILL.md").read_text()
        self.assertIn("最终构建不来自本 worktree", verify)
        self.assertNotIn("证据来自其他 worktree / 主检出的产物", verify)

    def test_recompute_performance_samples(self):
        self.install("--standalone")
        root = self.repo/".sdd"
        script = root/"templates/workitem/summarize.py.example"
        header = "experiment,scenario,variant,build,round,input,metric,unit,value,output,evid"
        self.assertIn(header, (root/"protocol/PERFORMANCE.md").read_text())
        data = [
            "A,warm,baseline,b1,1,set1,total,ms,11,ok,EVID-001",
            "A,warm,final,b2,1,set1,total,ms,6,ok,EVID-002",
            "A,warm,final,b2,2,set1,total,ms,9,ok,EVID-002",
            "A,warm,baseline,b1,2,set1,total,ms,10,ok,EVID-001",
        ]
        csv = self.repo/"rounds.csv"

        def run(lines, ok):
            csv.write_text("\n".join([header, *lines]), encoding="utf-8-sig")
            return self.call(sys.executable, script, csv, ok=ok)

        result = run(data + [line.replace("A,warm", "B,cold") for line in data], True)
        self.assertEqual(len(result.splitlines()), 5)
        self.assertIn("A,warm,total,ms,baseline,b1,2,10.5,10,11", result)
        self.assertIn("B,cold,total,ms,final,b2,2,7.5,6,9", result)
        for before, after in (("ok", "different"), ("set1", "set2"), ("ms", "s"),
                              ("b1", "b3"), (",2,", ",3,"), ("10", "NaN"),
                              ("10", "-1"), ("EVID-001", "")):
            with self.subTest(change=(before, after)):
                run(data[:-1] + [data[-1].replace(before, after)], False)
        for invalid in ([], data[:-1], data + data[:1]):
            run(invalid, False)
        # Different timing endpoints in one work item cannot form a pair.
        run([data[0].replace("total", "api"), data[1].replace("total", "ready")], False)
        # Single-version retest rows must not be mixed into the paired CSV.
        single_variant = data + ["C,warm,final,b3,1,set1,total,ms,5,ok,EVID-003"]
        run(single_variant, False)

    def test_performance_workitem_archiving_and_wiki_links(self):
        self.install()
        script = self.shared/"templates/workitem/summarize.py.example"
        header = "experiment,scenario,variant,build,round,input,metric,unit,value,output,evid\n"
        first_ev = self.repo/"workitems/20261201-api-latency/evidence"
        first_ev.mkdir(parents=True)
        first_report = first_ev/"review.md"
        first_report.write_text("api-latency\n", encoding="utf-8")
        first_csv = first_ev/"rounds.csv"
        first_csv.write_text(
            header +
            "exp1,warm,baseline,b1,1,set1,api,ms,20,ok,EVID-001\n"
            "exp1,warm,final,b2,1,set1,api,ms,12,ok,EVID-002\n",
            encoding="utf-8",
        )
        # Retest or changed timing boundary in the same active work item appends new groups without rewriting earlier rows.
        before_bytes = first_csv.read_bytes()
        with first_csv.open("a", encoding="utf-8") as handle:
            handle.write("exp2,cold,baseline,b1,1,set2,api,ms,30,ok,EVID-003\n")
            handle.write("exp2,cold,final,b2,1,set2,api,ms,18,ok,EVID-004\n")
            handle.write("exp3,warm,baseline,b1,1,set1,ready,ms,45,ok,EVID-005\n")
            handle.write("exp3,warm,final,b2,1,set1,ready,ms,28,ok,EVID-006\n")
        self.assertTrue(first_csv.read_bytes().startswith(before_bytes))
        summary1 = self.call(sys.executable, script, first_csv)
        self.assertIn("exp1,warm,api,ms,final,b2,1,12,12,12", summary1)
        self.assertIn("exp2,cold,api,ms,final,b2,1,18,18,18", summary1)
        self.assertIn("exp3,warm,ready,ms,final,b2,1,28,28,28", summary1)
        (first_ev.parent/"verify.md").write_text("[api](evidence/review.md)\n", encoding="utf-8")
        snapshot = {p: p.read_bytes() for p in first_ev.parent.rglob("*") if p.is_file()}

        # A subsequent work item with a different goal keeps its own report and preserves history.
        second_ev = self.repo/"workitems/20261205-list-ready/evidence"
        second_ev.mkdir(parents=True)
        second_report = second_ev/"README.md"
        second_report.write_text("list-ready\n", encoding="utf-8")
        second_csv = second_ev/"rounds.csv"
        second_csv.write_text(
            header +
            "exp1,warm,baseline,b2,1,set1,ready,ms,40,ok,EVID-001\n"
            "exp1,warm,final,b3,1,set1,ready,ms,25,ok,EVID-002\n",
            encoding="utf-8",
        )
        summary2 = self.call(sys.executable, script, second_csv)
        self.assertIn("exp1,warm,ready,ms,final,b3,1,25,25,25", summary2)
        (second_ev.parent/"verify.md").write_text("[list](evidence/README.md)\n", encoding="utf-8")
        for path, raw in snapshot.items():
            self.assertEqual(path.read_bytes(), raw)

        wiki_dir = self.repo/"docs/wiki"
        wiki_dir.mkdir(parents=True)
        for page in ("INDEX.md", "performance.md"):
            (wiki_dir/page).write_text(
                "- [api](../../workitems/20261201-api-latency/evidence/review.md)\n"
                "- [list](../../workitems/20261205-list-ready/evidence/README.md)\n",
                encoding="utf-8",
            )
            links = [(wiki_dir/m).resolve()
                     for m in re.findall(r"\]\(([^)]+)\)", (wiki_dir/page).read_text(encoding="utf-8"))]
            self.assertEqual([p.read_text(encoding="utf-8").strip() for p in links],
                             ["api-latency", "list-ready"])

    def test_acceptance_ids(self):
        templates = ROOT/"skills/wuxi-sdd-shared/templates/workitem"
        ids = re.findall(r"\bAC-\d{3}\b", (templates/"spec.md").read_text())
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)))
        for name in ("plan", "tasks", "verify"):
            text = (templates/(name+".md")).read_text()
            self.assertEqual(set(re.findall(r"\bAC-\d{3}\b", text)), set(ids), name)
        pattern = r"\| (TEST-\d{3}) \| (AC-\d{3}) \| (unit|integration|e2e) \|"
        planned = re.findall(pattern, (templates/"plan.md").read_text())
        self.assertEqual({ac for test, ac, kind in planned}, set(ids))
        self.assertEqual(len({test for test, ac, kind in planned}), len(planned))
        log = (templates/"verify-log.md").read_text()
        rows = re.findall(pattern + r" (EVID-\d{3}) \|", log)
        self.assertCountEqual(planned, [row[:3] for row in rows])
        self.assertEqual(len({row[3] for row in rows}), len(planned))
        report = (templates/"verify.md").read_text()
        pending = re.findall(pattern + r" (?:\| ){5}待验证 \|", report)
        self.assertCountEqual(planned, pending)
        self.assertNotRegex(report, r"EVID-\d{3}")
        self.assertNotIn("| pass |", log + report)

    def test_payment_example(self):
        for lang, suffix in (("en", ""), ("zh-CN", ".zh-CN")):
            name = f"payment{suffix}.md"
            text = (ROOT/"examples"/name).read_text()
            home = (ROOT/f"README{suffix}.md").read_text()
            self.assertIn(f"](examples/{name})", home)
            self.assertIn(f"](images/payment.{lang}.gif)", home)
            self.assertTrue((ROOT / f"images/payment.{lang}.gif").is_file())
            self.assertIn(f"](../images/payment.{lang}.svg)", text)
            self.assertIn("docs/wiki/lessons.md", text)
            self.assertIn("P-42", text)
            rows = re.findall(r"\| (TEST-\d{3}) \| (AC-\d{3}) \| (\w+) \| (EVID-\d{3}) \|", text)
            self.assertEqual(rows, [
                ("TEST-002", "AC-001", "integration", "EVID-001"),
                ("TEST-001", "AC-001", "unit", "EVID-002"),
                ("TEST-002", "AC-001", "integration", "EVID-003"),
            ], name)
            for test, _, _, evidence in rows[1:]:
                self.assertIn(f"{test} / {evidence}", text)

    def test_literal_slug_and_registered_path(self):
        self.baseline()
        self.call(self.tool, "create", "a.b")
        self.call(self.tool, "create", "axb")
        wrong = self.repo/"workitems/20260101-axb"
        wrong.mkdir(parents=True)
        (wrong/"meta.yaml").write_text('feature_branch: "feat/axb"\nworktree: ".worktrees/axb"\n')
        exact = self.repo/"workitems/20260102-a.b"
        exact.mkdir()
        (exact/"meta.yaml").write_text('feature_branch: "feat/a.b"\nworktree: ".worktrees/axb"\n')
        self.assertIn("不一致", self.call(self.tool, "sync", "a.b", ok=False))
        (exact/"meta.yaml").write_text('feature_branch: "feat/a.b"\nworktree: ".worktrees/a.b"\n')
        self.call(self.tool, "sync", "a.b")

    def test_clean_worktree_flow(self):
        self.baseline()
        self.call(self.tool, "create", "flow")
        self.call(self.tool, "rebase", "flow")
        self.call(self.tool, "merge", "flow", "--strategy", "ff", "--keep-worktree")
        self.call(self.tool, "remove", "flow", "--delete-branch")
        self.assertFalse((self.repo/".worktrees/flow").exists())
        self.assertFalse((self.repo/".worktrees").exists())

    def test_antigravity_host_blocks_create_by_default(self):
        self.baseline()
        self.env["ANTIGRAVITY_CONVERSATION_ID"] = "conv-fixture"
        try:
            out = self.call(self.tool, "create", "blocked", ok=False)
            self.assertIn("Antigravity", out)
            self.assertIn("adopt blocked", out)
            self.assertFalse((self.repo/".worktrees/blocked").exists())
            self.assertFalse((self.repo/".worktrees").exists())
            self.assertNotIn("feat/blocked", self.call("git", "branch", "--list"))
            self.call(self.tool, "create", "allowed-flag", "--allow-in-antigravity")
            self.assertTrue((self.repo/".worktrees/allowed-flag/.git").is_file())
            self.env["SDD_ALLOW_CREATE_IN_ANTIGRAVITY"] = "1"
            self.call(self.tool, "create", "allowed-env")
            self.assertTrue((self.repo/".worktrees/allowed-env/.git").is_file())
        finally:
            self.env.pop("ANTIGRAVITY_CONVERSATION_ID", None)
            self.env.pop("SDD_ALLOW_CREATE_IN_ANTIGRAVITY", None)

    def test_status_marks_merged_worktree_and_prefers_main_meta(self):
        self.baseline()
        self.call(self.tool, "create", "fresh")
        self.assertNotIn("已合入", self.call(self.tool, "status"))
        self.call(self.tool, "create", "done", "--dir", "@sibling/owned")
        wt = self.base/"owned/done"
        wi = wt/"workitems/20260417-done"
        wi.mkdir(parents=True)
        (wi/"meta.yaml").write_text(
            'feature_branch: "feat/done"\nworktree_name: "done"\n'
            'worktree: "@sibling/owned/done"\nphase: verify\nstatus: completed\n'
        )
        self.call("git", "add", ".", cwd=wt)
        self.call("git", "commit", "-qm", "Feature done", cwd=wt)
        self.call(self.tool, "merge", "done", "--strategy", "merge")
        main_meta = self.repo/"workitems/20260417-done/meta.yaml"
        main_meta.write_text(
            'feature_branch: "feat/done"\nworktree_name: "done"\n'
            'worktree: "@sibling/owned/done"\nphase: closeout\nstatus: completed\n'
            'merged_into: master\n'
        )
        status = self.call(self.tool, "status")
        done_line = [ln for ln in status.splitlines() if "feat/done" in ln][0]
        fresh_line = [ln for ln in status.splitlines() if "feat/fresh" in ln][0]
        self.assertIn("[closeout:completed]", done_line)
        self.assertIn("已合入，可清理", done_line)
        self.assertNotIn("已合入", fresh_line)
        (wt/"follow-up").write_text("still needed")
        self.call("git", "add", "follow-up", cwd=wt)
        self.call("git", "commit", "-qm", "More work after the merge", cwd=wt)
        status = self.call(self.tool, "status")
        self.assertNotIn("可清理", status)
        self.assertIn("新增提交", status)
        self.call(self.tool, "remove", "done", "--remove-external", "--delete-branch", "--merged", ok=False)
        self.assertTrue((wt/"follow-up").is_file())
        self.call("git", "show-ref", "--verify", "refs/heads/feat/done")

    def test_sketch_commit_example_keeps_worktree_mergeable(self):
        self.baseline()
        resolver = self.shared/"scripts/sdd-resolve.sh"
        implement = (self.shared.parent/"wuxi-sdd-implement/SKILL.md").read_text()
        example = re.search(r"`git add ([^`]*workitems/<feature>/sketch.md[^`]*)`", implement)
        self.assertIsNotNone(example)
        labels = [f"label-{n}.txt" for n in range(20)]
        for path in labels:
            (self.repo/path).write_text("old")
        self.call("git", "add", "--", *labels)
        self.call("git", "commit", "-qm", "Original labels")
        for count in (2, 20):
            with self.subTest(count=count):
                slug = f"labels-{count}"
                self.call(resolver, "worktree", "create", slug)
                wt = self.repo/".worktrees"/slug
                feature = f"20261224-{slug}"
                item = wt/"workitems"/feature
                item.mkdir(parents=True)
                meta = (
                    f"feature_id: {slug}\nbase_branch: master\nfeature_branch: feat/{slug}\n"
                    f'workitem_id: "20261224-120000-000-{count:06d}"\ncreated: "2026-12-24"\n'
                    f"worktree_name: {slug}\nworktree: .worktrees/{slug}\n"
                    "lane: sketch-implement\nrisk_level: low\nopen_questions: 0\nphase: implement\n")
                (item/"meta.yaml").write_text(meta + "status: in_progress\n")
                self.call(resolver, "worktree", "check", slug, cwd=wt)
                for path in labels[:count]:
                    (wt/path).write_text(f"new-{count}")
                self.assertTrue(all((wt/path).read_text() == f"new-{count}" for path in labels[:count]))
                (item/"sketch.md").write_text(f"AC-001 TEST-001 EVID-001 {count} labels checked\n")
                (item/"meta.yaml").write_text(meta + "status: completed\n")
                # Substitute only the arguments from the installed instruction, never execute shell text.
                args = example[1].replace("<feature>", feature).replace("<代码与测试>", " ".join(labels[:count]))
                self.call("git", "add", *args.split(), cwd=wt)
                self.call("git", "commit", "-qm", "Replace labels and record checks", cwd=wt)
                self.assertEqual("", self.call("git", "status", "--porcelain", cwd=wt))
                self.call(resolver, "worktree", "merge", slug)
                self.assertTrue(all((self.repo/path).read_text() == f"new-{count}" for path in labels[:count]))
                self.assertEqual((self.repo/"workitems"/feature/"meta.yaml").read_text(), meta + "status: completed\n")
                tracked = self.call("git", "ls-files", f"workitems/{feature}").splitlines()
                self.assertCountEqual([Path(path).name for path in tracked], ["sketch.md", "meta.yaml"])

    def test_routing_and_risk_policy_phase1(self):
        self.install()
        protocol = (self.shared/"protocol/SDD_PROTOCOL.md").read_text()
        routing = (self.shared/"protocol/AGENT_ROUTING.md").read_text()
        example = (self.shared/"templates/agent-routing.yaml.example").read_text()
        verify_tpl = (self.shared/"templates/workitem/verify.md").read_text()
        meta_tpl = (self.shared/"templates/workitem/meta.yaml").read_text()

        # File-count threshold removed across protocol and workflow skills.
        for path in (
            self.shared/"protocol/SDD_PROTOCOL.md",
            self.shared.parent/"wuxi-sdd-sketch/SKILL.md",
            self.shared.parent/"wuxi-sdd-implement/SKILL.md",
            self.shared.parent/"wuxi-sdd-loop/SKILL.md",
            self.shared.parent/"wuxi-sdd-wiki/SKILL.md",
        ):
            text = path.read_text()
            self.assertNotIn("≤ 3", text, path)
            self.assertNotIn("<= 3", text, path)

        # New installs default to risk-based review while keeping legacy key compatibility.
        self.assertIn("review_policy: risk", example)
        self.assertNotRegex(example, r"(?m)^\s*require_independent_review:\s*true\s*$")
        for term in ("review_policy: risk", "require_independent_review: true",
                     "两键同时存在且冲突时取严", "git diff <base_branch>...HEAD",
                     "sketch -> implement -> [review] -> [verify] -> closeout",
                     "不能凭 `.md` 后缀判微改", "Expected failures vs. verification regressions"):
            self.assertIn(term, protocol)
        self.assertIn("policies.review_policy", routing)
        self.assertIn("require_independent_review: true", routing)
        self.assertIn("risk_level", meta_tpl)
        self.assertIn("范围外 / 历史问题", verify_tpl)
        self.assertNotRegex(verify_tpl, r"EVID-\d+")

        # Sketch, implement, loop, review, and verify align on full-diff risk recheck and single-pass verify.
        sketch = (self.shared.parent/"wuxi-sdd-sketch/SKILL.md").read_text()
        self.assertIn("不限文件数", sketch)
        self.assertIn("风险等级", sketch)
        implement = (self.shared.parent/"wuxi-sdd-implement/SKILL.md").read_text()
        self.assertIn("git diff <base_branch>...HEAD", implement)
        self.assertIn("不设文件数上限", implement)
        loop = (self.shared.parent/"wuxi-sdd-loop/SKILL.md").read_text()
        self.assertIn("跨文件修复不强制补写 `plan.md`", loop)
        self.assertIn("TDD 预期红灯", loop)
        review = (self.shared.parent/"wuxi-sdd-review/SKILL.md").read_text()
        self.assertIn("仅凭降级自审不得放行合并", review)
        verify = (self.shared.parent/"wuxi-sdd-verify/SKILL.md").read_text()
        self.assertIn("首次全绿通过", verify)
        self.assertIn("git diff <base_branch>...HEAD", verify)
        self.assertIn("tasks -> implement -> [review] -> verify", protocol)
        # Validate 3x3 risk matrix semantics without coupling to heading numbering or trailing newlines.
        matrix_rows = {}
        for line in protocol.splitlines():
            if line.startswith("| **") and ("sketch-implement" in line or "standard" in line or "extended" in line):
                cols = [c.strip() for c in line.strip("|").split("|")]
                if len(cols) == 4:
                    matrix_rows[cols[0]] = cols[1:]
        self.assertEqual(len(matrix_rows), 3)
        for lane_label, cells in matrix_rows.items():
            self.assertIn("独立审查", cells[2], lane_label)
            self.assertIn("正式验证", cells[2], lane_label)
            if "sketch-implement" in lane_label:
                self.assertIn("草图", cells[0])
            if "extended" in lane_label:
                for cell in cells:
                    self.assertIn("独立审查", cell)
                    self.assertIn("正式验证", cell)

        # Merge prerequisites cover blocking states, signed-off conditional pass, and independent approval.
        for term in ("blocked", "paused", "rework", "awaiting_approval", "conditional_pass", "`approve`"):
            self.assertIn(term, protocol)
        self.assertNotIn("planned negative tests stay in `verify-log.md`", protocol)
        for name in ("EVID", "ISS"):
            row = next(line for line in protocol.splitlines() if line.startswith(f"| `{name}-xxx`"))
            self.assertIn("`sketch.md`", row)

        # Downstream skills reference shared policy/merge rules without pinning rigid section titles.
        for stage in (sketch, implement, loop, verify):
            self.assertIn("protocol/SDD_PROTOCOL.md", stage)
        self.assertRegex(loop, r"(复用|跳过).*证据|复用证据")
        self.assertIn("不进入 Phase D", loop)
        wiki = (self.shared.parent/"wuxi-sdd-wiki/SKILL.md").read_text()
        self.assertIn("workitems/*/sketch.md", wiki)
        release_tpl = (self.shared/"templates/workitem/release.md").read_text()
        self.assertRegex(release_tpl, r"(?m)^- Review: ")

    def test_wiki_structured_global_view(self):
        self.install()
        wiki = (self.shared.parent/"wuxi-sdd-wiki/SKILL.md").read_text()
        constitution = (self.shared.parent/"wuxi-sdd-constitution/SKILL.md").read_text()
        loop = (self.shared.parent/"wuxi-sdd-loop/SKILL.md").read_text()
        verify = (self.shared.parent/"wuxi-sdd-verify/SKILL.md").read_text()
        protocol = (self.shared/"protocol/SDD_PROTOCOL.md").read_text()

        def section(doc, start, end=None):
            self.assertIn(start, doc)
            body = doc.split(start, 1)[1]
            if end:
                self.assertIn(end, body)
                body = body.split(end, 1)[0]
            return body

        # Architecture & page contracts.
        contract = section(wiki, "## 单项目 `docs/wiki/` 结构与页面契约", "## 五大工作模式")
        for term in ("docs/wiki/INDEX.md", "不放更新日期列", "docs/wiki/overview.md",
                     "项目定位与边界", "核心业务主链路", "业务 ↔ 技术映射总表",
                     "全局约束与覆盖范围", "business/", "tech/", "反抄写"):
            self.assertIn(term, contract)

        # Mode 1: init (lightweight bootstrap + legacy compatibility).
        init_sec = section(wiki, "### 模式 1：`init`", "### 模式 2：`ingest`")
        for term in ("轻量冷启动", "overview.md", "优先索引"):
            self.assertIn(term, init_sec)

        # Mode 2: ingest (isolated docs/raw + versioned snapshots + parallel SRC-xxx recheck).
        ingest_sec = section(wiki, "### 模式 2：`ingest`", "### 模式 3：`query`")
        for term in ("docs/raw/", "不放入 `docs/wiki/`", "另存新文件", "SRC-xxx", "合回基线后再统一归并"):
            self.assertIn(term, ingest_sec)

        # Mode 3: query (layered by task + verification priority).
        query_sec = section(wiki, "### 模式 3：`query`", "### 模式 4：`sync`")
        for term in ("overview.md", "docs/raw/INDEX.md", "事实核验优先级"):
            self.assertIn(term, query_sec)

        # Mode 4: sync steps A/B/C (full merge range, YAML comment safety, legacy reuse, idempotency).
        step_a = section(wiki, "#### 步骤 A：", "#### 步骤 B：")
        for term in ("<before_merge>..<after_merge>", "<base_branch>...<feature_head>",
                     "git status --short", "FEAT-", "未提交改动取当天", "`meta.yaml` 用 `#"):
            self.assertIn(term, step_a)
        step_b = section(wiki, "#### 步骤 B：", "#### 步骤 C：")
        for term in ("旧版扁平", "优先就地更新既有页", "知识晋升", "原料晋升", "不移动或删除原工作项"):
            self.assertIn(term, step_b)
        step_c = section(wiki, "#### 步骤 C：", "### 模式 5：`lint`")
        for term in ("来源 Workitems", "已登记则不重复累加", ".sdd/constitution.md", "observing", "promoted"):
            self.assertIn(term, step_c)

        # Mode 5: lint (deterministic errors incl. raw orphans vs semantic warnings incl. legacy Sources).
        lint_sec = section(wiki, "### 模式 5：`lint`", "## 质量门禁")
        for term in ("确定性错误", "孤儿原料文件", "重复的 `SRC-xxx`", "语义提醒", "Sources"):
            self.assertIn(term, lint_sec)

        # Cross-skill consistency: constitution, loop, verify, and SDD_PROTOCOL share the same trigger & isolation.
        self.assertIn("docs/wiki/overview.md", constitution)
        self.assertIn("全局映射", loop)
        self.assertIn("横切技术机制", loop)
        self.assertIn("全局映射", verify)
        self.assertIn("横切技术机制", verify)
        self.assertIn("overview.md", protocol)
        self.assertIn("physically separate from `docs/wiki/`", protocol)
        closeout_line = next(line for line in protocol.splitlines() if line.startswith("- **Closeout**:"))
        self.assertIn("overview.md", closeout_line)
        self.assertIn("idempotently", closeout_line)
