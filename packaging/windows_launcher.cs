// Small GUI launcher. A real portable Python interpreter runs the app and lessons.
using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Windows.Forms;

internal static class Launcher {
    // Windows CommandLineToArgvW-compatible quoting, including trailing slashes.
    private static string Quote(string value) {
        var result = new StringBuilder("\"");
        int slashes = 0;
        foreach (char c in value) {
            if (c == '\\') { slashes++; continue; }
            if (c == '"') {
                result.Append('\\', slashes * 2 + 1);
                result.Append('"');
            } else {
                result.Append('\\', slashes);
                result.Append(c);
            }
            slashes = 0;
        }
        result.Append('\\', slashes * 2);
        result.Append('"');
        return result.ToString();
    }

    [STAThread]
    private static int Main(string[] args) {
        try {
            string root = AppDomain.CurrentDomain.BaseDirectory;
            string runtime = Path.Combine(root, "runtime");
            string app = Path.Combine(root, "app", "main.py");
            var arguments = new StringBuilder(Quote(app));
            foreach (string arg in args) arguments.Append(" ").Append(Quote(arg));
            var start = new ProcessStartInfo(Path.Combine(runtime, "pythonw.exe"),
                                             arguments.ToString());
            start.UseShellExecute = false;
            start.CreateNoWindow = true;
            start.WorkingDirectory = root;
            foreach (string key in new[] {"PYTHONHOME", "PYTHONPATH", "QT_PLUGIN_PATH",
                                         "QT_QPA_PLATFORM_PLUGIN_PATH"})
                start.EnvironmentVariables.Remove(key);
            start.EnvironmentVariables["CODERCRAFT_PYTHON"] =
                Path.Combine(runtime, "python.exe");
            start.EnvironmentVariables["PYTHONNOUSERSITE"] = "1";
            start.EnvironmentVariables["PYTHONDONTWRITEBYTECODE"] = "1";
            using (var process = Process.Start(start)) {
                process.WaitForExit();
                return process.ExitCode;
            }
        } catch (Exception error) {
            MessageBox.Show("Codercraft could not start.\nExtract the complete ZIP first.\n\n"
                            + error.Message, "Codercraft", MessageBoxButtons.OK,
                            MessageBoxIcon.Error);
            return 1;
        }
    }
}
