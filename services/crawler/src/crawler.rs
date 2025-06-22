use std::path::PathBuf;

use futures::StreamExt;
use ignore::WalkBuilder;
use tokio::{fs, sync::mpsc};
use tokio_stream::wrappers::ReceiverStream;

use crate::utils;

const MAX_FILE_SIZE: u64 = 1_000_000;
const ALLOWED_EXTS: [&str; 5] = ["py", "ts", "js", "jsx", "tsx"];

pub async fn crawl_repo(owner_name: &str, repo_name: &str) {
    let clone_path = utils::get_clone_dir(owner_name, repo_name).await.unwrap();

    let (tx, rx) = mpsc::channel::<PathBuf>(128);

    tokio::task::spawn_blocking(move || {
        let walker = WalkBuilder::new(clone_path).standard_filters(true).build();

        for result in walker {
            if let Ok(entry) = result {
                let path = entry.path();
                if path.is_file() {
                    if let Err(_) = tx.blocking_send(path.to_path_buf()) {
                        break;
                    }
                }
            }
        }
    });

    let mut stream = ReceiverStream::new(rx);

    while let Some(path) = stream.next().await {
        if let Ok(metadata) = fs::metadata(&path).await {
            if metadata.len() > MAX_FILE_SIZE {
                continue;
            }
        }

        if let Some(ext) = path.extension().and_then(|e| e.to_str()) {
            if !ALLOWED_EXTS.contains(&ext) {
                continue;
            }
        }
    }
}
