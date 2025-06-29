use tree_sitter::Node;

pub fn get_snippet_name(node: &Node, source_code_bytes: &[u8]) -> String {
    node.child_by_field_name("name")
        .and_then(|n| n.utf8_text(source_code_bytes).ok())
        .map(|s| s.to_string())
        .unwrap_or_else(|| "<no-name>".to_string())
}
