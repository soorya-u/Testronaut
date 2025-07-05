using System.ComponentModel;
using ModelContextProtocol;
using ModelContextProtocol.Server;
using TestronautMcp.Services;
using System.Text;
using System.Text.RegularExpressions;

namespace TestronautMcp.Tools;

[McpServerToolType]
public class Files(InstallationService installationService)
{

  private readonly InstallationService _installationService = installationService;

  [McpServerTool(Name = "get_file_contents", Title = "Get file or directory contents", ReadOnly = true), Description("Get the contents of a file or directory from a GitHub repository")]
  public async Task<string> GetFileContent(
    [Description("Repository owner (username or organization)")] string owner,
    [Description("Repository name")] string repo,
    [Description("Path to file/directory")] string path,
    [Description("Branch to get contents from")] string branch,
    [Description("Installation ID")] long installationId
  )
  {

    var hostname = "github.com";

    var installation = await _installationService.GetInstallationClient(hostname, owner, repo, installationId);

    byte[]? fileBytes = null;
    try
    {
      fileBytes = await installation.Repository.Content.GetRawContentByRef(owner, repo, path, branch);
    }
    catch (HttpRequestException e)
    {
      throw new McpException("unable to connect to github api", e, McpErrorCode.InternalError);
    }
    catch (Exception e)
    {
      throw new McpException("unexpected error", e, McpErrorCode.InternalError);

    }

    if (fileBytes is null) throw new McpException("unable to get file content", McpErrorCode.InternalError);

    var fileContent = Encoding.UTF8.GetString(fileBytes);
    var fileExtension = path.Split(".").LastOrDefault("code");

    return $$"""
## {{path}}

```{{fileExtension}}
{{Regex.Unescape(fileContent)}}
```
""";

  }

}