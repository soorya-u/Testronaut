using System.ComponentModel;
using ModelContextProtocol.Server;

namespace TestronautMcp.Tools;

[McpServerToolType]
public sealed partial class PullRequest
{

  [McpServerTool(Name = "get_pull_request", Title = "Get pull request details", ReadOnly = true), Description("Echoes a greeting to the specified user.")]
  public static string GetPullRequest(
    [Description("")] string owner,
    [Description("")] string repo,
    [Description("pullNumber")] uint prNumber
  )
  {


    return $"{owner}-{repo}-{prNumber}";
  }
}