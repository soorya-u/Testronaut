use tree_sitter::TreeCursor;

use crate::models::snippet::Snippet;
use crate::utils::snippet_name::get_snippet_name;

pub fn parse_python<'a>(
    snippets: &'a mut Vec<Snippet>,
    cursor: &mut TreeCursor,
    source: &[u8],
    extension: &str,
) {
    let current_node = cursor.node();
    let node_kind = current_node.kind();
    let node_text = current_node
        .utf8_text(source)
        .unwrap_or("[Error getting text]")
        .to_string();

    let start_line_number: u128 = current_node.start_position().row as u128 + 1;
    let end_line_number: u128 = current_node.end_position().row as u128 + 1;
    let snippet_extension = extension.to_string();
    let snippet_name = get_snippet_name(&current_node, source);

    match node_kind {
        "function_definition" => {
            let snippet_type = if current_node
                .parent()
                .map_or(false, |p| p.kind() == "class_definition")
            {
                "method" // A function inside a class is a method
            } else {
                "function" // Otherwise, it's a top-level function
            }
            .to_string();

            snippets.push(Snippet {
                snippet_name,
                snippet_type,
                snippet_content: node_text,
                snippet_extension,
                start_line_number,
                end_line_number,
            });
        }
        "class_definition" => {
            snippets.push(Snippet {
                snippet_name,
                snippet_type: node_kind.to_string(), // class_definition
                snippet_content: node_text,
                snippet_extension,
                start_line_number,
                end_line_number,
            });
        }
        // Python doesn't have direct 'struct' or 'union' keywords like C/C++ or Rust.
        // Classes are often used for data structures. We will classify them as "class".
        // If a more specific "struct-like" classification is needed, it would
        // require custom heuristics based on class content (e.g., no methods, just __init__).
        // For now, these are covered by "class_definition".
        "decorated_definition" => {
            // This is for decorated functions/classes, get the actual function/class
            if let Some(definition_node) = current_node.named_child(1) {
                // 0 is usually 'decorator', 1 is definition
                let definition_kind = definition_node.kind();
                let definition_text = definition_node
                    .utf8_text(source)
                    .unwrap_or("[Error getting text]")
                    .to_string();
                let start = definition_node.start_position().row as u128 + 1;
                let end = definition_node.end_position().row as u128 + 1;

                if definition_kind == "function_definition" {
                    let snippet_name = get_snippet_name(&definition_node, source);
                    let snippet_type = if definition_node
                        .parent()
                        .map_or(false, |p| p.kind() == "class_definition")
                    {
                        "decorated-method"
                    } else {
                        "decorated-function"
                    }
                    .to_string();
                    snippets.push(Snippet {
                        snippet_name,
                        snippet_type,
                        snippet_content: definition_text,
                        snippet_extension: snippet_extension.clone(),
                        start_line_number: start,
                        end_line_number: end,
                    });
                } else if definition_kind == "class_definition" {
                    let snippet_name = get_snippet_name(&definition_node, source);
                    snippets.push(Snippet {
                        snippet_name,
                        snippet_type: "decorated-class".to_string(),
                        snippet_content: definition_text,
                        snippet_extension: snippet_extension.clone(),
                        start_line_number: start,
                        end_line_number: end,
                    });
                }
            }
        }
        _ => {
            // Handle other top-level statements for Python
            if current_node
                .parent()
                .map_or(false, |p| p.kind() == "module")
            {
                // Python's root is typically 'module'
                let mut snippet_name = node_kind.to_string();
                let mut snippet_type = "top_level_statement".to_string();

                if !current_node.is_extra()
                    && !node_text.trim().is_empty()
                    && node_kind != "function_definition"
                    && node_kind != "class_definition"
                    && node_kind != "decorated_definition"
                {
                    // Exclude already handled types

                    if node_kind == "expression_statement" {
                        if let Some(expr_node) = current_node.named_child(0) {
                            snippet_name = format!("Expression: {}", expr_node.kind());
                        }
                    } else if node_kind == "import_statement"
                        || node_kind == "import_from_statement"
                    {
                        snippet_name = "Import Statement".to_string();
                        snippet_type = "import".to_string();
                    } else if node_kind == "if_statement" {
                        snippet_name = "If Statement".to_string();
                    } else if node_kind == "for_statement" || node_kind == "while_statement" {
                        snippet_name =
                            format!("{} Loop", node_kind.split('_').next().unwrap_or("Unknown"));
                    } else if node_kind == "assignment" {
                        // For top-level assignments like PI = 3.14 or data = {}
                        if let Some(left_hand_side) = current_node.child_by_field_name("left") {
                            snippet_name = format!(
                                "Assignment: {}",
                                left_hand_side.utf8_text(source).unwrap_or("Unknown Target")
                            );
                        } else {
                            snippet_name = "Assignment".to_string();
                        }
                    } else if node_kind == "with_statement" {
                        snippet_name = "With Statement".to_string();
                    } else if node_kind == "try_statement" {
                        snippet_name = "Try-Except Statement".to_string();
                    } else if node_kind == "return_statement" {
                        snippet_name = "Return Statement".to_string();
                    } else if node_kind == "assert_statement" {
                        snippet_name = "Assert Statement".to_string();
                    }

                    snippets.push(Snippet {
                        snippet_name,
                        snippet_type,
                        snippet_content: node_text,
                        snippet_extension,
                        start_line_number,
                        end_line_number,
                    });
                }
            }
        }
    }
}
