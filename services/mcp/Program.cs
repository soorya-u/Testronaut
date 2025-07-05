using StackExchange.Redis;
using GitHubJwt;

using TestronautMcp.Interface;
using TestronautMcp.Services;
using TestronautMcp.Utilities;

DotNetEnv.Env.Load();

VariableUtility.CheckVariableExistance();
var redisUrl = Environment.GetEnvironmentVariable("REDIS_CONNECTION_STRING")!;

var builder = WebApplication.CreateBuilder(args);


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