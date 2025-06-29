use tree_sitter::TreeCursor;

use crate::models::snippet::Snippet;
use crate::utils::snippet_name::get_snippet_name;

pub fn parse_javascript<'a>(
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
        "function_declaration" => {
            snippets.push(Snippet {
                snippet_name,
                snippet_type: node_kind.to_string(),
                snippet_content: node_text,
                snippet_extension,
                start_line_number,
                end_line_number,
            });
        }
        "class_declaration" => {
            snippets.push(Snippet {
                snippet_name,
                snippet_type: node_kind.to_string(),
                snippet_content: node_text,
                snippet_extension,
                start_line_number,
                end_line_number,
            });
        }
        "method_definition" => {
            // Captures methods defined within a class (e.g., `method() {}` or `static method() {}`)
            // We check the parent to ensure it's actually part of a class body.
            if current_node
                .parent()
                .map_or(false, |p| p.kind() == "class_body")
            {
                snippets.push(Snippet {
                    snippet_name,
                    snippet_type: node_kind.to_string(),
                    snippet_content: node_text,
                    snippet_extension,
                    start_line_number,
                    end_line_number,
                });
            }
        }
        "public_field_definition" => {
            // Captures class fields (properties) in modern JavaScript classes
            // (e.g., `someField = 123;`)
            if current_node
                .parent()
                .map_or(false, |p| p.kind() == "class_body")
            {
                snippets.push(Snippet {
                    snippet_name,
                    snippet_type: "class_field".to_string(), // More descriptive type
                    snippet_content: node_text,
                    snippet_extension,
                    start_line_number,
                    end_line_number,
                });
            }
        }
        // For `interface` and `type` in TypeScript, which JavaScript grammar might not parse well
        // These will often be caught by the generic top-level statement logic if not explicitly handled.
        // Adding explicit (though potentially non-matching) checks here for clarity.
        "interface_declaration" => {
            // This relies on a grammar that explicitly defines 'interface_declaration'
            snippets.push(Snippet {
                snippet_name,
                snippet_type: "interface".to_string(),
                snippet_content: node_text,
                snippet_extension,
                start_line_number,
                end_line_number,
            });
        }
        "type_alias_declaration" => {
            // This relies on a grammar that explicitly defines 'type_alias_declaration'
            snippets.push(Snippet {
                snippet_name,
                snippet_type: "type_alias".to_string(),
                snippet_content: node_text,
                snippet_extension,
                start_line_number,
                end_line_number,
            });
        }
        _ => {
            // This block attempts to capture "top-level statements" that aren't
            // explicitly function or class declarations.
            // A node is considered top-level if its direct parent is the 'program' node.
            if current_node
                .parent()
                .map_or(false, |p| p.kind() == "program")
            {
                let mut snippet_name = node_kind.to_string(); // Default name for generic statements
                let mut snippet_type = "top_level_statement".to_string();

                // Special handling for arrow functions assigned to variables at the top level.
                // (e.g., `const myArrowFunction = () => {};`)
                if node_kind == "lexical_declaration" || node_kind == "variable_declaration" {
                    let mut var_cursor = current_node.walk();
                    // Iterate through children of the declaration to find variable declarators
                    for var_child in current_node.children(&mut var_cursor) {
                        if var_child.kind() == "variable_declarator" {
                            // Check if the value assigned to the variable is an arrow function
                            if let Some(value_node) = var_child.child_by_field_name("value") {
                                if value_node.kind() == "arrow_function" {
                                    snippet_type = "arrow_function".to_string();
                                    snippets.push(Snippet {
                                        snippet_name: snippet_name.clone(),
                                        snippet_type: snippet_type.clone(),
                                        snippet_content: node_text.clone(), // Use the whole declaration's text
                                        snippet_extension: snippet_extension.clone(),
                                        start_line_number: start_line_number.clone(),
                                        end_line_number: end_line_number.clone(),
                                    });
                                    // Skip further processing of this current_node in this loop iteration
                                    // and move to the next sibling of the original current_node
                                    cursor.goto_next_sibling();
                                    continue; // Continue to the next top-level item directly
                                }
                            }
                        }
                    }
                }

                // For other top-level statements:
                // Exclude nodes that are typically handled as "extra" (like comments)
                // or are anonymous/empty (like whitespace nodes).
                // Also ensure we don't re-add function/class declarations already processed.
                // Ensure the node isn't a direct child of a processed function/class (e.g., a statement inside `greet` function is not top-level)
                if !current_node.is_extra() && !node_text.trim().is_empty() &&
                               node_kind != "function_declaration" && node_kind != "class_declaration" &&
                               node_kind != "method_definition" && node_kind != "public_field_definition" &&
                               // Avoid adding variable declarations again if they contain arrow functions that were already processed
                               !(node_kind == "lexical_declaration" || node_kind == "variable_declaration" && snippet_type == "arrow_function") &&
                               node_kind != "interface_declaration" && node_kind != "type_alias_declaration"
                {
                    // Try to get a more specific name for top-level statements if possible
                    if node_kind == "expression_statement" {
                        // For `console.log("...")` or `a + b;`
                        if let Some(expression_node) = current_node.named_child(0) {
                            snippet_name = format!("Expression: {}", expression_node.kind());
                        }
                    } else if node_kind == "if_statement" {
                        snippet_name = "If Statement".to_string();
                    } else if node_kind == "for_statement" || node_kind == "while_statement" {
                        snippet_name =
                            format!("{} Loop", node_kind.split('_').next().unwrap_or("Unknown"));
                    } else if node_kind == "import_statement" {
                        snippet_name = "Import Statement".to_string();
                    } else if node_kind == "export_statement" {
                        snippet_name = "Export Statement".to_string();
                    } else if node_kind == "debugger_statement" {
                        snippet_name = "Debugger Statement".to_string();
                    } else if node_kind == "try_statement" {
                        snippet_name = "Try-Catch Statement".to_string();
                    } else if node_kind == "return_statement" {
                        snippet_name = "Return Statement".to_string();
                    } else if node_kind == "switch_statement" {
                        snippet_name = "Switch Statement".to_string();
                    } else if node_kind == "empty_statement" {
                        // Don't add empty statements
                        // Do nothing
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
