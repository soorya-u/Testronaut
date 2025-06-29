pub mod javascript;
pub mod python;

use tree_sitter::Node;

use self::javascript::parse_javascript;
use crate::{crawler::snippets::python::parse_python, models::snippet::Snippet};

pub async fn extract_snippets<'a>(
    root_node: &Node<'a>,
    source: &'a [u8],
    extension: &'a str,
) -> Vec<Snippet> {
    let mut result = Vec::new();
    let mut cursor = root_node.walk();

    loop {
        match extension {
            "js" | "jsx" | "ts" | "tsx" => {
                parse_javascript(&mut result, &mut cursor, source, extension)
            }
            "py" => parse_python(&mut result, &mut cursor, source, extension),

            _ => continue,
        };

        if cursor.goto_first_child() {
            continue;
        }

        if cursor.goto_next_sibling() {
            continue;
        }
        let mut found_sibling_after_going_up = false;
        while cursor.goto_parent() {
            if cursor.goto_next_sibling() {
                found_sibling_after_going_up = true;
                break;
            }
        }
        if !found_sibling_after_going_up {
            break;
        }
    }

    result
}
