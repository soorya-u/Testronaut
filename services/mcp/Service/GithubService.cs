using System.IdentityModel.Tokens.Jwt;
using System.Security.Cryptography;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Tokens;
using Octokit;
using TestronautMcp.Interface;
using TestronautMcp.Models;
using System.Net.Http.Headers;
using System.Text.Json;

namespace TestronautMcp.Services;

public class GithubService
{
  private readonly ICacheService _cache;
  private readonly GithubAppCredentials _creds;
  private readonly HttpClient _client;

  public GithubService(ICacheService cache, IOptions<GithubAppCredentials> creds)
  {
    _cache = cache;
    _creds = creds.Value;

    _client = new HttpClient();
    _client.BaseAddress = new Uri("https://api.github.com");
    _client.DefaultRequestHeaders.Add("Accept", AcceptHeaders.StableVersionJson);
  }



  public async Task<string> GetInstallationToken(long installationId)
  {
    string cacheKey = $"github:installation:{installationId}:token";

    var token = await _cache.Get(cacheKey);
    if (token is not null) return token;

    var jwt = generateJwt();

    _client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", jwt);

    var route = $"/app/installations/{installationId}/access_tokens";
    var response = await _client.PostAsync(route, null);

    response.EnsureSuccessStatusCode();

    var json = await response.Content.ReadAsStringAsync();
    using var doc = JsonDocument.Parse(json);

    var newToken = doc.RootElement.GetProperty("token").GetString();
    var expiresAt = doc.RootElement.GetProperty("expires_at").GetDateTime();

    if (newToken is null) throw new InvalidDataException("New token is null");

    var ttl = expiresAt - DateTime.UtcNow - TimeSpan.FromMinutes(5);

    await _cache.Set(cacheKey, newToken, ttl);

    return newToken;

  }

  private string generateJwt()
  {
    var key = new RsaSecurityKey(RSA.Create());
    key.Rsa.ImportFromPem(_creds.PrivateKey);

    var creds = new SigningCredentials(key, SecurityAlgorithms.RsaSha256);
    var handler = new JwtSecurityTokenHandler();

    var jwt = handler.CreateJwtSecurityToken(
      issuer: _creds.AppId.ToString(),
      issuedAt: DateTime.UtcNow,
      expires: DateTime.UtcNow.AddMinutes(10),
      signingCredentials: creds
    );

    return handler.WriteToken(jwt);
  }
}