using System.CommandLine;

var rootCommand = new RootCommand("DualSub - Tales of Arise dual subtitle mod generator");
rootCommand.SetHandler(() => Console.WriteLine("Use a subcommand. Try --help."));
return await rootCommand.InvokeAsync(args);
