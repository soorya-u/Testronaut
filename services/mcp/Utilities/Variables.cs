using System;

namespace TestronautMcp.Utilities;

public class VariableUtility
{

  public static void CheckVariableExistance()
  {

    string[] variables = { "TOKEN_SERVICE_URL", "REDIS_CONNECTION_STRING" };

    foreach (var variable in variables)
      if (string.IsNullOrEmpty(Environment.GetEnvironmentVariable(variable)))
        throw new ApplicationException($"No {variable} Environment Varaible Found");

  }

}