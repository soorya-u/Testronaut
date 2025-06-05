using System.Text;
using Octokit;

namespace TestronautMcp.Utilities;

public class TreeNode
{
  public string Name = string.Empty;
  public bool IsFile;
  public Dictionary<string, TreeNode> Children = new();
}

public class TreeUtility
{

  private const int INDENT_LEVEL = 4;

  public static string GetTree(TreeResponse tree, string prefix)
  {

    var root = buildTree(tree.Tree);

    var sb = new StringBuilder();
    sb.AppendLine(prefix);

    appendTree(root, "└── ", "", sb);

    return sb.ToString();
  }

  private static TreeNode buildTree(IReadOnlyList<TreeItem> items)
  {
    var root = new TreeNode { Name = "", IsFile = false };

    foreach (var item in items)
    {
      var parts = item.Path.Split("/");
      var current = root;

      foreach (var part in parts)
      {
        if (!current.Children.ContainsKey(part))
          current.Children[part] = new TreeNode { Name = part };

        current = current.Children[part];
      }

      current.IsFile = item.Type == TreeType.Blob;

    }

    return root;

  }

  private static void appendTree(TreeNode node, string prefix, string indent, StringBuilder sb)
  {
    var entries = node.Children.Values
      .OrderBy(n => n.IsFile)
      .ThenBy(n => n.Name)
      .ToList();

    for (int i = 0; i < entries.Count; i++)
    {
      var entry = entries[i];
      bool isLast = i == entries.Count - 1;

      string newPrefix = isLast ? "└── " : "├── ";
      string newIndent = indent + (isLast ? new string(' ', INDENT_LEVEL) : "│" + new string(' ', INDENT_LEVEL - 1));

      sb.AppendLine($"{indent}{newPrefix}{entry.Name}");

      if (!entry.IsFile)
        appendTree(entry, newPrefix, newIndent, sb);
    }
  }


}