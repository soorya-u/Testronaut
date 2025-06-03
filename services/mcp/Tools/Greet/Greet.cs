using System.ComponentModel;
using ModelContextProtocol.Server;

namespace TestronautMcp.Tools;

[McpServerToolType]
public sealed partial class GreetingTool
{

  [McpServerTool(Name = "echo"), Description("Echoes a greeting to the specified user.")]
  public static string Echo1(string username)
  {
    return $"Hello, {username}! (from MCP HTTP server)";
  }
}