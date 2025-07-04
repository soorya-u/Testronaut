mod snippets;

use std::path::PathBuf;

use futures::StreamExt;
use ignore::WalkBuilder;
use tokio::{fs, sync::mpsc};
use tokio_stream::wrappers::ReceiverStream;
use tracing::error;
use tree_sitter::Parser;

use crate::{
    parser::snippets::extract_snippets,
    utils::{directory, extension},
};

const MAX_FILE_SIZE: u64 = 1_000_000;
const ALLOWED_EXTS: [&str; 5] = ["py", "ts", "js", "jsx", "tsx"];

pub async fn crawl_repo(owner_name: &str, repo_name: &str) {
    let clone_path = directory::get_clone_dir(owner_name, repo_name)
        .await
        .unwrap();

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
    let mut parser = Parser::new();

    while let Some(path) = stream.next().await {
        if let Ok(metadata) = fs::metadata(&path).await {
            if metadata.len() > MAX_FILE_SIZE {
                continue;
            }
        }

        let ext = match path.extension().and_then(|e| e.to_str()) {
            Some(e) if ALLOWED_EXTS.contains(&e) => e,
            _ => continue,
        };

        let lang = match extension::get_language_by_extension(ext) {
            Some(l) => l,
            None => continue,
        };

        let content = match fs::read_to_string(&path).await {
            Ok(c) => c,
            Err(_) => continue,
        };

        if parser.set_language(&lang).is_err() {
            error!("Failed to set language for: {:?}", path);
            continue;
        }

        let tree = match parser.parse(&content, None) {
            Some(t) => t,
            None => continue,
        };

        let root_node = tree.root_node();

        let snippets = extract_snippets(&root_node, content.as_bytes(), ext).await;
    }
}
