"""No NuGet downloads: projects target an installed SDK's local framework packs."""
import re
import shutil
from pathlib import Path
from threading import Event
from config import COMPILE_TIMEOUT, RUN_TIMEOUT
from core.models import RunResult
from core.runners.process import execute
from core.toolchains import mono_tools


class CSharpRunner:
    def run(self, source: str, directory: Path, stdin="", assertions="", cancel: Event | None = None):
        dotnet = shutil.which("dotnet")
        if dotnet:
            sdks = execute([dotnet, "--list-sdks"], directory, 5, cancel=cancel)
            versions = re.findall(r"^(\d+)\.(\d+)\.\d+", sdks.stdout, re.M)
            if versions:
                major = max(int(v[0]) for v in versions)
                if major >= 6:
                    return self._dotnet(dotnet, major, source, directory, stdin, cancel, assertions)
        tools = mono_tools()
        if tools:
            mcs, mono = tools
            path, binary = directory / "Program.cs", directory / "Program.exe"
            path.write_text(source, encoding="utf-8")
            command = [mcs, "-out:" + str(binary), str(path)]
            if assertions:
                command += ["-main:CodercraftCheckpoint", str(self._harness(directory, assertions))]
            result = execute(command, directory, COMPILE_TIMEOUT, cancel=cancel)
            if result.status == "ok":
                return execute([mono, str(binary)], directory, RUN_TIMEOUT, stdin, cancel)
            if result.status == "error":
                result.status = "compile_error"
            return result
        return RunResult("missing", tool=".NET SDK or Mono")

    def _harness(self, directory, assertions):
        path = directory / "Checkpoint.cs"
        path.write_text(
            "using System;\nusing System.Collections.Generic;\nusing System.Linq;\nusing System.IO;\n"
            "public static class CodercraftCheckpoint {\n"
            "public static void Expect(bool condition, string message = \"Checkpoint needs another look\") {\n"
            "if (!condition) throw new Exception(message);\n}\n"
            "public static void Main() {\n" + assertions + "\n}\n}\n", encoding="utf-8")
        return path

    def _dotnet(self, tool, major, source, directory, stdin, cancel, assertions=""):
        (directory / "Program.cs").write_text(source, encoding="utf-8")
        startup = ""
        if assertions:
            self._harness(directory, assertions)
            startup = "<StartupObject>CodercraftCheckpoint</StartupObject>"
        (directory / "Codercraft.csproj").write_text(
            '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>'
            f'<OutputType>Exe</OutputType><TargetFramework>net{major}.0</TargetFramework>'
            '<ImplicitUsings>enable</ImplicitUsings><Nullable>enable</Nullable>'
            f'<NuGetAudit>false</NuGetAudit>{startup}</PropertyGroup></Project>', encoding="utf-8")
        (directory / "NuGet.Config").write_text(
            '<configuration><packageSources><clear /></packageSources></configuration>', encoding="utf-8")
        env = {"DOTNET_CLI_HOME": str(directory / ".dotnet"),
               "NUGET_PACKAGES": str(directory / ".packages")}
        result = execute([tool, "build", "--nologo", "--verbosity", "quiet", "-o", "out"],
                         directory, COMPILE_TIMEOUT, cancel=cancel, extra_env=env)
        if result.status != "ok":
            if any(code in result.stdout + result.stderr for code in ("NETSDK", "NU1100", "NU1301")):
                return RunResult("missing", stderr=result.stdout + result.stderr, tool="local .NET targeting packs")
            if result.status == "error":
                result.status = "compile_error"
            return result
        # Running the built DLL avoids a second restore/build during the 10s run.
        return execute([tool, str(directory / "out" / "Codercraft.dll")],
                       directory, RUN_TIMEOUT, stdin, cancel, env)
