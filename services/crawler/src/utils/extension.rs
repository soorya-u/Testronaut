use tree_sitter::Language;

pub fn get_language_by_extension(extension: &str) -> Option<Language> {
    let lang_fn = match extension {
        "js" => Some(tree_sitter_javascript::LANGUAGE),
        "ts" => Some(tree_sitter_typescript::LANGUAGE_TYPESCRIPT),
        "tsx" | "jsx" => Some(tree_sitter_typescript::LANGUAGE_TSX),
        "py" => Some(tree_sitter_python::LANGUAGE),
        _ => None,
    };

    match lang_fn {
        Some(builder) => Some(Language::new(builder)),
        None => None,
    }
}
