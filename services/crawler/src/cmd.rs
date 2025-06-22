use std::{path::Path, process::Command};
use tokio::fs;
use url::Url;

use crate::utils;

pub async fn clone_repo(
    owner_name: &str,
    repo_name: &str,
    installation_token: &str,
) -> Result<(), Box<dyn std::error::Error>> {
    let url = Url::parse(
        format!(
            "https://x-access-token:{}@github.com/{}/{}",
            installation_token, owner_name, repo_name
        )
        .as_str(),
    )
    .unwrap();

    let clone_path = utils::get_clone_dir(owner_name, repo_name).await?;

    let status = Command::new("git")
        .args([
            "clone",
            "--depth=1",
            "--single-branch",
            url.as_str(),
            clone_path.as_str(),
        ])
        .status()?;

    if status.success() {
        Ok(())
    } else {
        Err("Failed to clone repo".into())
    }
}
