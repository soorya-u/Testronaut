using System.ComponentModel;
using ModelContextProtocol.Server;

namespace TestronautMcp.Tools;

[McpServerToolType]
public sealed class GreetingTool
{
  public GreetingTool() { }

  [McpServerTool, Description("Echoes a greeting to the specified user.")]
  public static string Echo(string username)
  {
    return $"Hello, {username}! (from MCP HTTP server)";
  }
}