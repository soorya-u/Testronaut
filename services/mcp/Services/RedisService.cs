using TestronautMcp.Interface;
using StackExchange.Redis;

namespace TestronautMcp.Services;

public class RedisService(IConnectionMultiplexer redis) : ICacheService
{
  private readonly IDatabase _db = redis.GetDatabase(0);
  public async Task<string?> Get(string key)
  {
    var value = await _db.StringGetAsync(key);
    return value.HasValue ? value.ToString() : null;
  }

  public async Task Set(string key, string value, TimeSpan ttl)
  {
    await _db.StringSetAsync(key, value, ttl);
  }
}