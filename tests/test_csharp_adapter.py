"""Exercise toolchain routing without requiring a system-wide .NET installation."""
from pathlib import Path
from unittest.mock import patch
from core.models import RunResult
from core.runners.csharp import CSharpRunner


def test_dotnet_targets_installed_sdk_and_clears_remote_sources(tmp_path):
    calls = []

    def execute(command, cwd, timeout, *args, **kwargs):
        calls.append(command)
        if "--list-sdks" in command:
            return RunResult("ok", "8.0.100 [/sdk]\n9.0.100 [/sdk]\n")
        return RunResult("ok", "moon\n" if str(command[-1]).endswith("Codercraft.dll") else "")

    with patch("core.runners.csharp.shutil.which", return_value="/tools/dotnet"), \
         patch("core.runners.csharp.execute", side_effect=execute):
        result = CSharpRunner().run('Console.WriteLine("moon");', tmp_path)
    assert result.status == "ok" and result.stdout == "moon\n"
    assert "<TargetFramework>net9.0</TargetFramework>" in (tmp_path / "Codercraft.csproj").read_text()
    assert "<clear />" in (tmp_path / "NuGet.Config").read_text()
    assert any("build" in command for command in calls)
    assert not any("add" in command or "install" in command for command in calls)


def test_runtime_only_dotnet_falls_back_to_mono(tmp_path):
    calls = []

    def execute(command, cwd, timeout, *args, **kwargs):
        calls.append(command)
        return RunResult("ok", "")

    with patch("core.runners.csharp.shutil.which", return_value="/tools/dotnet"), \
         patch("core.runners.csharp.mono_tools", return_value=("/tools/mcs", "/tools/mono")), \
         patch("core.runners.csharp.execute", side_effect=execute):
        result = CSharpRunner().run("class Program { static void Main() {} }", tmp_path)
    assert result.status == "ok"
    assert any(command[0] == "/tools/mcs" for command in calls)
    assert any(command[0] == "/tools/mono" for command in calls)


def test_missing_local_targeting_pack_produces_setup_guide(tmp_path):
    def execute(command, cwd, timeout, *args, **kwargs):
        if "--list-sdks" in command:
            return RunResult("ok", "8.0.100 [/sdk]\n")
        return RunResult("error", "error NU1100: Missing local framework pack", returncode=1)

    with patch("core.runners.csharp.shutil.which", return_value="/tools/dotnet"), \
         patch("core.runners.csharp.execute", side_effect=execute):
        result = CSharpRunner().run("class Program {}", tmp_path)
    assert result.status == "missing"
    assert "targeting packs" in result.tool


def test_mono_assertion_harness_selects_entry_point_and_imports_framework_helpers(tmp_path):
    calls = []

    def execute(command, *args, **kwargs):
        calls.append(command)
        return RunResult("ok", "")

    with patch("core.runners.csharp.shutil.which", return_value=None), \
         patch("core.runners.csharp.mono_tools", return_value=("/tools/mcs", "/tools/mono")), \
         patch("core.runners.csharp.execute", side_effect=execute):
        result = CSharpRunner().run("public class Program{public static void Main(){}}",
                                    tmp_path, assertions="Expect(new List<int>().Count==0);")
    assert result.status == "ok"
    assert "-main:CodercraftCheckpoint" in calls[0]
    harness = (tmp_path/"Checkpoint.cs").read_text()
    assert "using System.Collections.Generic;" in harness
    assert "using System.Linq;" in harness and "using System.IO;" in harness
