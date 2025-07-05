using System.ComponentModel;
using ModelContextProtocol;
using ModelContextProtocol.Server;
using TestronautMcp.Services;
using TestronautMcp.Utilities;

namespace TestronautMcp.Tools;

[McpServerToolType]
public class Repository(InstallationService installationService)
{

  public class TreeNode
  {
    public string Name = string.Empty;
    public bool IsFile;
    public Dictionary<string, TreeNode> Children = new();
  }

  private readonly InstallationService _installationService = installationService;

  [McpServerTool(Name = "get_repo_tree", Title = "Get Repository File Structure Tree", ReadOnly = true), Description("Get the tree structure of a Github repository")]
  public async Task<string> GetRepoTree(
    [Description("Repository owner (username or organization)")] string owner,
    [Description("Repository name")] string repo,
    [Description("Branch to get contents from")] string branch,
    [Description("Installation ID")] long installationId
  )
  {
     var hostname = "github.com";

    var installation = await _installationService.GetInstallationClient(hostname, owner, repo, installationId);

    Octokit.TreeResponse? tree = null;

    try
    {
      tree = await installation.Git.Tree.GetRecursive(owner, repo, branch);
    }
    catch (HttpRequestException e)
    {
      throw new McpException("unable to connect to github api", e, McpErrorCode.InternalError);
    }
    catch (Exception e)
    {
      throw new McpException("unexpected error", e, McpErrorCode.InternalError);
    }

    if (tree is null) throw new McpException("no tree found", McpErrorCode.InternalError);


    var prefix = """
Directory structure:
.
""";

    var result = TreeUtility.GetTree(tree, prefix);

    Console.WriteLine(result);

    return result;
  }
}