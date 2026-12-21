#!/usr/bin/env python3
# version: 0.11.1
# author: harry.ran
"""Integration tests use throwaway repositories with no remote or user configuration."""
import json
import os
import re
import shutil
from pathlib import Path
import subprocess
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
        self.call("git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                  "commit", "-qm", "Isolated test fixture")

    def test_cli_fresh_install_and_worktree(self):
        self.env["LC_ALL"] = "C.UTF-8"
        self.call("git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                  "commit", "--allow-empty", "-qm", "Existing project")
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
        self.call("git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                  "commit", "-qm", "Omit one installed file")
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
        self.call("git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                  "commit", "--allow-empty", "-qm", "Existing project")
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
        self.call("git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                  "commit", "-qm", "Feature done", cwd=wt)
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
        self.call("git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                  "commit", "-qm", "More work after the merge", cwd=wt)
        status = self.call(self.tool, "status")
        self.assertNotIn("可清理", status)
        self.assertIn("新增提交", status)
        self.call(self.tool, "remove", "done", "--remove-external", "--delete-branch", "--merged", ok=False)
        self.assertTrue((wt/"follow-up").is_file())
        self.call("git", "show-ref", "--verify", "refs/heads/feat/done")
