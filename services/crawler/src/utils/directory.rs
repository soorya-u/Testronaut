use std::{
    env, fs,
    path::{Path, PathBuf},
};

pub fn get_clone_dir(
    owner_name: &str,
    repo_name: &str,
) -> Result<PathBuf, Box<dyn std::error::Error>> {
    let root_path = env::var("CLONE_DIR").unwrap_or("./temp".into());

    let clone_path = Path::new(&root_path).join(owner_name).join(repo_name);

    if clone_path.exists() {
        fs::remove_dir_all(&clone_path)?
    }

    fs::create_dir_all(&clone_path)?;

    Ok(clone_path)
}
