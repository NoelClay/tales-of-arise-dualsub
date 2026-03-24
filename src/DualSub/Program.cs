using System.CommandLine;
using DualSub.Commands;

var rootCommand = new RootCommand("DualSub - Tales of Arise dual subtitle mod generator");
rootCommand.AddCommand(AllCommand.Create());

// Uninstall command
var uninstallCmd = new Command("uninstall", "Remove dual subtitle mod");
var gameDirUninstall = new Option<string>("--game-dir", "Game installation directory") { IsRequired = true };
uninstallCmd.AddOption(gameDirUninstall);
uninstallCmd.SetHandler((string gd) =>
{
    var path = DualSub.Infrastructure.GamePaths.ModPakPath(gd);
    if (File.Exists(path)) { File.Delete(path); Console.WriteLine("Mod removed."); }
    else Console.WriteLine("No mod found.");
}, gameDirUninstall);
rootCommand.AddCommand(uninstallCmd);

return await rootCommand.InvokeAsync(args);
