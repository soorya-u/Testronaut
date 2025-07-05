using Octokit;
using TestronautMcp.Interface;
using GitHubJwt;
using Grpc.Net.Client;
using TestroTokenClient;

namespace TestronautMcp.Services;

public class InstallationService(ICacheService cache, GitHubJwtFactory gitHubJwtFactory)
{
  private readonly ICacheService _cache = cache;
  private readonly GitHubJwtFactory _gitHubJwtFactory = gitHubJwtFactory;

  public async Task<GitHubClient> GetInstallationClient(string hostName, string ownerName, string repositoryName, long installationId)
  {

    var token = await getInstallationToken(hostName, ownerName, repositoryName, installationId);
    var header = $"Testronaut-Installation{installationId}";

    return new GitHubClient(new ProductHeaderValue(header))
    {
      Credentials = new Credentials(token)
    };
  }

  private async Task<string> getInstallationToken(string hostName, string ownerName, string repositoryName, long installationId)
  {

    var tokenServiceUrl = Environment.GetEnvironmentVariable("TOKEN_SERVICE_URL")
                ?? throw new InvalidDataException("No TOKEN_SERVICE_URL Environment Varaible Found");

    using var channel = GrpcChannel.ForAddress(tokenServiceUrl);
    var client = new Token.TokenClient(channel);

    var response = await client.GetGithubTokenAsync(new TokenRequest
    {
      Hostname = hostName,
      InstallationId = installationId,
      OwnerName = ownerName,
      RepositoryName = repositoryName,
    });

    return response.Token;

  }

}