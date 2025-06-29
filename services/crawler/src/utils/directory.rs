use std::{env, path::Path};
use tokio::fs;

pub async fn get_clone_dir(
    owner_name: &str,
    repo_name: &str,
) -> Result<String, Box<dyn std::error::Error>> {
    let env = env::var("RUST_ENV").unwrap_or(String::from("development"));

    let root_path: &str;

    if env == "development" {
        root_path = "./temp";
    } else {
        root_path = "/tmp";
    }

    let clone_path = Path::new(root_path).join(owner_name).join(repo_name);

    if !clone_path.exists() {
        fs::create_dir_all(&clone_path).await?;
    }

    Ok(String::from(
        clone_path.to_str().expect("Unable to get clone path"),
    ))
}
