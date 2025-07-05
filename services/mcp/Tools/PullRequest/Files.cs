using System.ComponentModel;
using ModelContextProtocol;
using ModelContextProtocol.Server;
using TestronautMcp.Services;

namespace TestronautMcp.Tools;

[McpServerToolType]
public class PullRequest(InstallationService installationService)
{

  private readonly InstallationService _installationService = installationService;

  [McpServerTool(Name = "get_pull_request_files", Title = "Get pull request files", ReadOnly = true), Description("Get the files changed in a specific pull request.")]
  public async Task<string> GetPullRequestFiles(
    [Description("Repository owner")] string owner,
    [Description("Repository name")] string repo,
    [Description("Pull request number")] int prNumber,
    [Description("Installation ID")] long installationId
  )
  {
     var hostname = "github.com";

    var installation = await _installationService.GetInstallationClient(hostname, owner, repo, installationId);

    IReadOnlyList<Octokit.PullRequestFile>? files = null;

    try
    {
      files = await installation.PullRequest.Files(owner, repo, prNumber);
    }
    catch (HttpRequestException e)
    {
      throw new McpException("unable to connect to github api", e, McpErrorCode.InternalError);
    }
    catch (Exception e)
    {
      throw new McpException("unexpected error", e, McpErrorCode.InternalError);
    }

    if (files is null || !files.Any()) throw new McpException("unable to get pull request diff files", McpErrorCode.InternalError);

    // TODO: Not all files needs to be sent. Files like jpg should be ignored. These files should be specified in either Dashboard or testronaut.yml

    var changedFiles = files.Select(file => $$"""
### File: {{file.FileName}}

- **Status**: {{file.Status}}
- **Additions**: {{file.Additions}}
- **Deletions**: {{file.Deletions}}

#### Changes:
{{(!string.IsNullOrEmpty(file.Patch) ? file.Patch : "No changes found in patch.")}}
"""
    );

    return string.Join("\n", changedFiles);

  }
}