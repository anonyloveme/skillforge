import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import skillforge_validate as sv


class McpTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "mcp.json"
        self.config = json.loads((ROOT / "examples/mcp/mcp.json").read_text())
        self.server = self.config["mcpServers"]["catalog"]

    def run_cli(self, expected, *args):
        self.path.write_text(json.dumps(self.config))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sv.main(["validate", str(self.path), *args])
        self.assertEqual(code, expected, out.getvalue())
        return out.getvalue()

    def test_example_and_local_server(self):
        self.run_cli(0, "--strict")
        self.config["mcpServers"]["local"] = {
            "transport": "stdio", "command": "never-executed",
            "permissions": {"filesystem": "read", "network": "none", "shell": "none"},
            "tools": {"find": {"filesystem": "read"}},
        }
        self.run_cli(0, "--strict")

    def test_excess_grant_warns_and_fails_strict(self):
        self.server["permissions"]["network"] = "write"
        self.assertIn("SF-MCP-005", self.run_cli(0))
        self.run_cli(1, "--strict")

    def test_undeclared_access(self):
        self.server["tools"]["remove"] = {"filesystem": "write"}
        self.assertIn("SF-MCP-004", self.run_cli(1))

    def test_invalid_permissions(self):
        for value in ({"shell": "*"}, {"unknown": "read"}, {"network": []}, None):
            self.server["tools"]["lookup"] = value
            self.assertIn("SF-MCP-003", self.run_cli(1))

    def test_invalid_transport_or_tool_list(self):
        for field, value in (("transport", "stdio"), ("url", "file:///tmp"),
                             ("tools", {}), ("tools", {"*": {}})):
            with self.subTest(field=field):
                old = self.server[field]
                self.server[field] = value
                self.assertIn("SF-MCP-002", self.run_cli(1))
                self.server[field] = old

    def test_redacted_credentials(self):
        for field, value in (("env", {"DB_PASSWORD": "private-value"}),
                             ("headers", {"Authorization": "Bearer private-value"}),
                             ("url", "https://user:private-value@example.org"),
                             ("args", ["--token", "private-value"])):
            with self.subTest(field=field):
                old = self.server.get(field)
                self.server[field] = value
                result = self.run_cli(1, "--format", "json")
                self.assertNotIn("private-value", result)
                self.assertIn("SF-MCP-006", result)
                self.assertGreater(json.loads(result)["summary"]["errors"], 0)
                self.assertNotIn("private-value", self.run_cli(1))
                if old is None:
                    del self.server[field]
                else:
                    self.server[field] = old

    def test_credentials_in_query_and_placeholders(self):
        self.server["env"] = {"ACCESS_TOKEN": "${env:TOKEN}"}
        self.run_cli(0, "--strict")
        self.server["url"] += "?api_key=private-value"
        self.assertIn("SF-MCP-006", self.run_cli(1))

    def test_duplicate_keys_and_invalid_bytes(self):
        for raw in (b'{"mcpServers": {}, "mcpServers": {}}', b'\xff', b'{'):
            self.path.write_bytes(raw)
            self.assertEqual(sv.validate_mcp(str(self.path))[0].rule, "SF-MCP-001")

    def test_invalid_document(self):
        for self.config in ([], {}, {"mcpServers": {"broken": []}}):
            self.assertIn("SF-MCP-001", self.run_cli(1))
