using StackExchange.Redis;
using GitHubJwt;

using TestronautMcp.Interface;
using TestronautMcp.Services;

DotNetEnv.Env.Load();

var appId = Environment.GetEnvironmentVariable("GITHUB_APP_ID")
                ?? throw new InvalidDataException("No GITHUB_APP_ID Environment Varaible Found");
var redisUrl = Environment.GetEnvironmentVariable("REDIS_CONNECTION_STRING")
                ?? throw new InvalidDataException("No REDIS_CONNECTION_STRING Environment Varaible Found");

var builder = WebApplication.CreateBuilder(args);


builder.Services.AddSingleton(sp =>
  new GitHubJwtFactory(
    new FilePrivateKeySource("Keys/private-key.pem"),
    new GitHubJwtFactoryOptions
    {
      AppIntegrationId = int.Parse(appId),
      ExpirationSeconds = 600 // 10 minutes
    }
  )
);

builder.Services.AddSingleton<IConnectionMultiplexer>(
    await ConnectionMultiplexer.ConnectAsync(redisUrl)
);

builder.Services.AddSingleton<ICacheService, RedisService>();
builder.Services.AddSingleton<InstallationService>();

builder.Services
    .AddMcpServer()
    .WithHttpTransport()
    .WithToolsFromAssembly();

var app = builder.Build();

app.MapMcp("/mcp");
app.Run();