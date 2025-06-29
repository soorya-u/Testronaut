use serde::Deserialize;

#[derive(Debug, Deserialize, Default)]
pub struct Snippet {
    #[serde(rename = "name")]
    pub snippet_name: String,
    #[serde(rename = "type")]
    pub snippet_type: String,
    #[serde(rename = "content")]
    pub snippet_content: String,
    #[serde(rename = "extension")]
    pub snippet_extension: String,
    #[serde(rename = "startLineNumber")]
    pub start_line_number: u128,
    #[serde(rename = "endLineNumber")]
    pub end_line_number: u128,
}
