using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Text;
using System.Windows.Forms;

[assembly: AssemblyTitle("Sega Rally 2006 Recomp")]
[assembly: AssemblyDescription("Portable launcher for Sega Rally 2006 Recomp")]
[assembly: AssemblyCompany("PipeKnight")]
[assembly: AssemblyProduct("Sega Rally 2006 Recomp")]
[assembly: AssemblyVersion(SegaRally2006Recomp.Version + ".0")]
[assembly: AssemblyFileVersion(SegaRally2006Recomp.Version + ".0")]
[assembly: AssemblyInformationalVersion(SegaRally2006Recomp.Version)]

internal static class SegaRally2006Recomp
{
    internal const string Version = "0.1.19";
    private const string Backend = "ps2-native-recomp-157e1781de61c1b338986a8f6350024838c048f1.zip";
    private const string Help =
        "Sega Rally 2006 Recomp\n\n" +
        "SegaRally2006Recomp.exe [--disc PATH] [--data-dir PATH] [--setup-dir PATH]\n" +
        "              [--prepare | --inspect-disc | --direct]\n" +
        "              [--fullscreen | --windowed] [--widescreen] [--wide-camera]\n" +
        "              [--presentation standard|sdl]\n" +
        "              [--road-filter off|2|4] [--mip-filter guest|base|blend] [--window-size WIDTHxHEIGHT] [--render-scale 1..4|6|8|auto|low-spec|low-spec-single] [--vsync auto|on|off]\n" +
        "              [--controller-layout classic|racing-triggers|wheel]\n" +
        "              [--frame-limit N] [--headless] [--no-save]\n\n" +
        "Choose a retail PlayStation 2 ISO. The launcher builds the runner locally.\n" +
        "Use --version to print the launcher version.";

    [STAThread]
    private static int Main(string[] args)
    {
        if (args.Length == 1 && args[0] == "--version")
        {
            Console.WriteLine("Sega Rally 2006 Recomp " + Version);
            return 0;
        }
        if (args.Length == 1 && args[0] == "--help")
        {
            Console.WriteLine(Help);
            return 0;
        }
        try { return Run(args); }
        catch (ArgumentException error) { Console.Error.WriteLine(error.Message); return 2; }
        catch (IOException error) { Console.Error.WriteLine(error.Message); return 3; }
        catch (UnauthorizedAccessException error) { Console.Error.WriteLine(error.Message); return 3; }
        catch (Win32Exception error) { Console.Error.WriteLine(error.Message); return 3; }
    }

    private static int Run(string[] args)
    {
        string disc = null;
        string data = Environment.GetEnvironmentVariable("RECOMPLAUNCHER_DATA");
        string setup = null;
        string mode = "Play";
        bool direct = false;
        bool fullscreen = false;
        var options = new List<string>();
        for (int i = 0; i < args.Length; i++)
        {
            switch (args[i])
            {
                case "--disc": disc = Value(args, ref i); break;
                case "--data-dir": data = Value(args, ref i); break;
                case "--setup-dir": setup = Value(args, ref i); break;
                case "--prepare": mode = "Prepare"; break;
                case "--inspect-disc": mode = "Inspect"; break;
                case "--direct": direct = true; break;
                case "--fullscreen": fullscreen = true; break;
                case "--windowed": fullscreen = false; break;
                case "--wide-camera": options.Add("-WideCamera"); break;
                case "--widescreen": options.Add("-Widescreen"); break;
                case "--no-save": options.Add("-NoSave"); break;
                case "--headless": options.Add("-Headless"); break;
                case "--frame-limit": AddOption(options, "-FrameLimit", Value(args, ref i)); break;
                case "--vsync":
                    string sync = Value(args, ref i).ToLowerInvariant();
                    if (sync != "auto" && sync != "on" && sync != "off")
                        throw new ArgumentException("VSync must be auto, on or off.");
                    AddOption(options, "-VSync", sync);
                    break;
                case "--presentation":
                    string presentation = Value(args, ref i).ToLowerInvariant();
                    if (presentation != "standard" && presentation != "sdl")
                        throw new ArgumentException("Presentation must be standard or sdl.");
                    AddOption(options, "-Presentation", presentation);
                    break;
                case "--road-filter":
                    string road = Value(args, ref i);
                    if (road != "off" && road != "2" && road != "4") throw new ArgumentException("Choose --road-filter off, 2 or 4.");
                    AddOption(options, "-RoadFilter", road);
                    break;
                case "--mip-filter":
                    string mip = Value(args, ref i);
                    if (mip != "guest" && mip != "base" && mip != "blend") throw new ArgumentException("Choose --mip-filter guest, base or blend.");
                    AddOption(options, "-MipFilter", mip);
                    break;
                case "--render-scale": AddOption(options, "-RenderScale", Value(args, ref i)); break;
                case "--controller-layout":
                    string layout = Value(args, ref i);
                    if (layout != "classic" && layout != "racing-triggers" && layout != "wheel")
                        throw new ArgumentException("Controller layout must be classic, racing-triggers or wheel.");
                    AddOption(options, "-ControllerLayout", layout);
                    break;
                case "--window-size": AddOption(options, "-WindowSize", Value(args, ref i)); break;
                default:
                    if (args[i].StartsWith("-", StringComparison.Ordinal) || disc != null)
                        throw new ArgumentException("Unknown argument " + args[i]);
                    disc = args[i];
                    break;
            }
        }

        data = Path.GetFullPath(String.IsNullOrEmpty(data)
            ? Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "SegaRally2006RecompData") : data);
        setup = Path.GetFullPath(String.IsNullOrEmpty(setup) ? Path.Combine(data, "cache", "setup") : setup);
        string lastDisc = Path.Combine(data, "disc.txt");
        if (disc == null && !direct && mode == "Play")
        {
            using (var picker = new OpenFileDialog())
            {
                picker.Title = "Select your Sega Rally 2006 PS2 disc";
                picker.Filter = "PS2 DVD images (*.iso)|*.iso";
                if (File.Exists(lastDisc)) picker.FileName = File.ReadAllText(lastDisc).Trim();
                if (picker.ShowDialog() != DialogResult.OK) return 0;
                disc = picker.FileName;
            }
        }
        if (disc == null || !File.Exists(disc) || !String.Equals(Path.GetExtension(disc), ".iso", StringComparison.OrdinalIgnoreCase))
            throw new ArgumentException("Choose a readable retail PS2 DVD ISO.");
        if (direct && mode != "Play") throw new ArgumentException("--direct is a play option.");

        string support = InstallSupport(data);
        if (direct)
        {
            string python = Path.Combine(setup, "portable", "python", "python.exe");
            if (!File.Exists(python)) throw new IOException("Run --prepare with this disc before using --direct.");
            var prepared = new List<string> {
                "-B", "-I", Path.Combine(support, "scripts", "Run-PreparedWindows.py"),
                "-Disc", Path.GetFullPath(disc), "-DataDirectory", data, "-SetupDirectory", setup
            };
            prepared.AddRange(options);
            if (fullscreen) prepared.Add("-Fullscreen");
            return RunProcess(python, prepared, data);
        }

        var command = new List<string> {
            "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned", "-File", Path.Combine(support, "scripts", "Run-Windows.ps1"),
            "-Disc", Path.GetFullPath(disc), "-Mode", mode, "-DataDirectory", data, "-SetupDirectory", setup,
            "-BackendArchive", Path.Combine(support, "sources", Backend)
        };
        command.AddRange(options);
        if (fullscreen) command.Add("-Fullscreen");
        if (mode != "Inspect") File.WriteAllText(lastDisc, Path.GetFullPath(disc), Encoding.UTF8);
        string powershell = Path.Combine(Environment.SystemDirectory, "WindowsPowerShell", "v1.0", "powershell.exe");
        return RunProcess(powershell, command, data) == 0 ? 0 : 3;
    }

    private static int RunProcess(string program, List<string> command, string data)
    {
        var start = new ProcessStartInfo(program) {
            UseShellExecute = false,
            Arguments = String.Join(" ", command.ConvertAll(Quote)),
            WorkingDirectory = data
        };
        // Let Windows PowerShell construct its module path even when launched from PowerShell 7.
        start.EnvironmentVariables.Remove("PSModulePath");
        using (var process = Process.Start(start))
        {
            process.WaitForExit();
            return process.ExitCode;
        }
    }

    private static string Value(string[] args, ref int index)
    {
        if (++index == args.Length || String.IsNullOrWhiteSpace(args[index]) || args[index].StartsWith("--", StringComparison.Ordinal))
            throw new ArgumentException("Missing value for " + args[index - 1]);
        return args[index];
    }

    private static void AddOption(List<string> args, string name, string value)
    {
        args.Add(name);
        args.Add(value);
    }

    private static string InstallSupport(string data)
    {
        Assembly assembly = typeof(SegaRally2006Recomp).Assembly;
        // Resolve short Windows names before comparing the root with full resource paths.
        string location = Path.GetFullPath(Path.Combine(data, "support",
            Version + "-" + assembly.ManifestModule.ModuleVersionId.ToString("N")));
        // A second launch can arrive while Windows is replacing a damaged file.
        using (var gate = new System.Threading.Mutex(false,
            @"Local\RecompSupport-" + assembly.ManifestModule.ModuleVersionId.ToString("N")))
        {
            try
            {
                if (!gate.WaitOne(TimeSpan.FromSeconds(30)))
                    throw new IOException("Timed out waiting for another launcher to finish setup.");
            }
            catch (System.Threading.AbandonedMutexException)
            {
                // The previous launcher exited. We own the mutex and must check every file.
            }
            try { RestoreSupport(assembly, location); }
            finally { gate.ReleaseMutex(); }
        }
        return location;
    }

    private static void RestoreSupport(Assembly assembly, string location)
    {
        foreach (string name in assembly.GetManifestResourceNames())
        {
            if (!name.StartsWith("support/", StringComparison.Ordinal)) continue;
            string file = Path.GetFullPath(Path.Combine(location, name.Substring("support/".Length)));
            if (!file.StartsWith(location + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
                throw new IOException("Invalid launcher resource path.");
            using (Stream source = assembly.GetManifestResourceStream(name))
            using (var contents = new MemoryStream())
            {
                if (source == null) throw new IOException("Missing launcher resource: " + name);
                source.CopyTo(contents);
                WriteSupportFile(file, contents.ToArray());
            }
        }
    }

    private static void WriteSupportFile(string file, byte[] contents)
    {
        if (MatchesSupportFile(file, contents)) return;

        Directory.CreateDirectory(Path.GetDirectoryName(file));
        string temporary = file + "." + Guid.NewGuid().ToString("N") + ".tmp";
        try
        {
            File.WriteAllBytes(temporary, contents);
            if (File.Exists(file))
                File.Replace(temporary, file, null, true);
            else
                File.Move(temporary, file);
        }
        catch (IOException)
        {
            // Another launch may have published the same complete file while this copy was being written.
            if (!MatchesSupportFile(file, contents)) throw;
        }
        finally
        {
            File.Delete(temporary);
        }
    }

    private static bool MatchesSupportFile(string file, byte[] contents)
    {
        try
        {
            using (var saved = new FileStream(file, FileMode.Open, FileAccess.Read, FileShare.Read | FileShare.Delete))
            {
                if (saved.Length != contents.Length) return false;
                byte[] buffer = new byte[Math.Min(contents.Length, 65536)];
                int offset = 0;
                while (offset < contents.Length)
                {
                    int count = saved.Read(buffer, 0, Math.Min(buffer.Length, contents.Length - offset));
                    if (count == 0) return false;
                    for (int i = 0; i < count; ++i)
                        if (buffer[i] != contents[offset + i]) return false;
                    offset += count;
                }
                return true;
            }
        }
        catch (FileNotFoundException) { return false; }
        catch (DirectoryNotFoundException) { return false; }
    }

    private static string Quote(string value)
    {
        var result = new StringBuilder("\"");
        int slashes = 0;
        foreach (char character in value)
        {
            if (character == '\\') { slashes++; continue; }
            if (character == '"') result.Append('\\', slashes * 2 + 1);
            else result.Append('\\', slashes);
            result.Append(character);
            slashes = 0;
        }
        result.Append('\\', slashes * 2);
        return result.Append('"').ToString();
    }
}
