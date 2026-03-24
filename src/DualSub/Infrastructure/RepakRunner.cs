using System.Diagnostics;

namespace DualSub.Infrastructure;

public class RepakRunner
{
    private readonly string _repakPath;
    private readonly string _aesKey;

    public RepakRunner(string repakPath, string aesKey)
    {
        _repakPath = repakPath;
        _aesKey = aesKey;
    }

    public void Extract(string pakPath, string outputDir, string includePattern)
    {
        Run($"-a {_aesKey} unpack -f -o \"{outputDir}\" -i \"{includePattern}\" \"{pakPath}\"");
    }

    public void Pack(string inputDir, string outputPak)
    {
        Run($"pack --version V5 \"{inputDir}\" \"{outputPak}\"");
    }

    private void Run(string arguments)
    {
        var psi = new ProcessStartInfo(_repakPath, arguments)
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true,
        };
        var proc = Process.Start(psi) ?? throw new Exception("Failed to start repak");
        proc.WaitForExit(300_000);
        if (proc.ExitCode != 0)
        {
            var err = proc.StandardError.ReadToEnd();
            throw new Exception($"repak failed (exit {proc.ExitCode}): {err}");
        }
    }
}
