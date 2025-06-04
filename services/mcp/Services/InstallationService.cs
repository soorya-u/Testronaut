using Octokit;
using TestronautMcp.Interface;
using GitHubJwt;

namespace TestronautMcp.Services;

public class InstallationService(ICacheService cache, GitHubJwtFactory gitHubJwtFactory)
{
  private readonly ICacheService _cache = cache;
  private readonly GitHubJwtFactory _gitHubJwtFactory = gitHubJwtFactory;

  public async Task<GitHubClient> GetInstallationClient(long installationId)
  {

    var token = await getInstallationToken(installationId);
    var header = $"Testronaut-Installation{installationId}";

    return new GitHubClient(new ProductHeaderValue(header))
    {
      Credentials = new Credentials(token)
    };
  }

  private async Task<string> getInstallationToken(long installationId)
  {
    string cacheKey = $"github:installation:{installationId}:token";

    var token = await _cache.Get(cacheKey);
    if (!string.IsNullOrEmpty(token?.Trim())) return token;

    var jwt = _gitHubJwtFactory.CreateEncodedJwtToken();

    var appClient = new GitHubClient(new ProductHeaderValue("MyApp"))
    {
      Credentials = new Credentials(jwt, AuthenticationType.Bearer)
    };
    if (appClient is null) throw new Exception("App client could not be created");


    var response = await appClient.GitHubApps.CreateInstallationToken(installationId);
    if (response is null) throw new Exception("Unable to get installation token");

    var ttl = response.ExpiresAt - DateTime.UtcNow - TimeSpan.FromMinutes(5);

    await _cache.Set(cacheKey, response.Token, ttl);

    return response.Token;

  }

}