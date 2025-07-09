use serde::Deserialize;

#[derive(Debug, Deserialize)]
pub struct QueuePayload {
    pub hostname: String,
    #[serde(rename = "ownerName")]
    pub owner_name: String,
    #[serde(rename = "repositoryName")]
    pub repo_name: String,
    #[serde(rename = "installationId")]
    pub installation_id: i64
}
