using StackExchange.Redis;
using TestronautMcp.Interface;
using TestronautMcp.Models;
using TestronautMcp.Services;

DotNetEnv.Env.Load();

var appId = Environment.GetEnvironmentVariable("GITHUB_APP_ID")
                ?? throw new InvalidDataException("No GITHUB_APP_ID Environment Varaible Found");
var redisUrl = Environment.GetEnvironmentVariable("REDIS_CONNECTION_STRING")
                ?? throw new InvalidDataException("No REDIS_CONNECTION_STRING Environment Varaible Found");
var privateKey = await File.ReadAllTextAsync("Keys/private-key.pem")
                ?? throw new InvalidDataException("Private key cannot be empty");

var builder = WebApplication.CreateBuilder(args);

builder.Services.Configure<GithubAppCredentials>(config =>
{
  config.AppId = appId;
  config.PrivateKey = privateKey;
});

builder.Services.AddSingleton<IConnectionMultiplexer>(
    await ConnectionMultiplexer.ConnectAsync(redisUrl)
);

builder.Services.AddSingleton<ICacheService, RedisService>();
builder.Services.AddSingleton<GithubService>();

builder.Services
    .AddMcpServer()
    .WithHttpTransport()
    .WithToolsFromAssembly();

var app = builder.Build();

app.MapMcp("/mcp");
app.Run();