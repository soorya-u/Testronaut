use crate::utils::directory;
use std::{error::Error, fs, path::PathBuf};
use tokio::process::Command;
use tracing::{debug, error};
use url::Url;

pub struct Cloner<'a> {
    hostname: &'a str,
    owner_name: &'a str,
    repo_name: &'a str,
    pub path: PathBuf,
}

impl<'a> Cloner<'a> {
    pub fn new(hostname: &'a str, owner_name: &'a str, repo_name: &'a str) -> Self {
        let path = directory::get_clone_dir(owner_name, repo_name).unwrap();

        return Self {
            path,
            hostname,
            owner_name,
            repo_name,
        };
    }

    pub async fn clone_repo(&self, installation_token: String) -> Result<(), Box<dyn Error>> {
        debug!(
            "cloning the repository: {}",
            format!(
                "https://{}/{}/{}",
                self.hostname, self.owner_name, self.repo_name
            )
        );

        let url_str = format!(
            "https://x-access-token:{}@{}/{}/{}.git",
            installation_token, self.hostname, self.owner_name, self.repo_name
        );

        let url = Url::parse(&url_str).map_err(|e| {
            error!("Failed to parse URL '{}': {}", url_str, e);
            e
        })?;

        debug!(
            "cloning the repository: {}",
            format!(
                "https://{}/{}/{}",
                self.hostname, self.owner_name, self.repo_name
            )
        );

        let clone_path = self.path.to_str().ok_or_else(|| {
            let msg = format!("Failed to convert clone path to string: {:?}", self.path);
            error!("{}", msg);
            msg
        })?;

        let status = Command::new("git")
            .args([
                "clone",
                "--depth=1",
                "--single-branch",
                url.as_str(),
                clone_path,
            ])
            .status()
            .await
            .map_err(|e| {
                error!("error while executing command: {:?}", e);
                e
            })?;

        if status.success() {
            debug!(
                "cloning repository {} completed",
                format!(
                    "https://{}/{}/{}",
                    self.hostname, self.owner_name, self.repo_name
                )
            );
            Ok(())
        } else {
            error!("Git clone command failed with status: {:?}", status);
            Err("Failed to clone repo".into())
        }
    }
}

impl<'a> Drop for Cloner<'a> {
    fn drop(&mut self) {
        let parent_path = self.path.parent().unwrap();
        match fs::remove_dir_all(parent_path) {
            Ok(_) => debug!("Successfully removed directory"),
            Err(e) => error!("unable to remove directory: {}", e),
        }
    }
}
