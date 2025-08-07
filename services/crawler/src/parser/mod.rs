mod snippets;

use std::{path::PathBuf, pin::Pin};

use crate::{models::snippet::Snippet, parser::snippets::extract_snippets, utils::extension};
use async_stream::stream;
use futures::StreamExt;
use ignore::WalkBuilder;
use tokio::{fs, sync::mpsc};
use tokio_stream::{wrappers::ReceiverStream, Stream};
use tracing::{debug, error};
use tree_sitter::Parser;

const MAX_FILE_SIZE: u64 = 1_000_000;
const ALLOWED_EXTS: [&str; 5] = ["py", "ts", "js", "jsx", "tsx"];

pub struct CodeParser {
    tx: mpsc::Sender<PathBuf>,
    rx: mpsc::Receiver<PathBuf>,
    clone_path: PathBuf,
}

impl CodeParser {
    pub fn new(clone_path: PathBuf) -> Self {
        let (tx, rx) = mpsc::channel::<PathBuf>(128);
        Self { tx, rx, clone_path }
    }

    fn crawl_repo(tx: mpsc::Sender<PathBuf>, clone_path: PathBuf) {
        let walker = WalkBuilder::new(&clone_path).standard_filters(true).build();

        for result in walker {
            if let Ok(entry) = result {
                let path = entry.path();
                if path.is_file() {
                    if tx.blocking_send(path.to_path_buf()).is_err() {
                        break;
                    }
                }
            }
        }
    }

    fn parse_files_stream(self) -> Pin<Box<dyn Stream<Item = Snippet> + Send>> {
        Box::pin(stream! {
            let mut parser = Parser::new();
            let mut stream = ReceiverStream::new(self.rx);

            while let Some(path) = stream.next().await {

                let path_str = path.to_str().unwrap_or("error getting path");

                debug!("parsing {:?}", path_str);

                if let Ok(metadata) = fs::metadata(&path).await {
                    if metadata.len() > MAX_FILE_SIZE {
                         debug!("file size exceeded for {:?}", path_str);
                        continue
                    }
                }

                let ext = match path.extension().and_then(|e| e.to_str()) {
                    Some(e) if ALLOWED_EXTS.contains(&e) => e,
                    _ => {
                        debug!("extention not allowed {:?}", path_str);
                        continue
                    }
                };

                let lang = match extension::get_language_by_extension(ext) {
                    Some(l) => l,
                    None => {
                        debug!("language not supported {:?}", path_str);
                        continue
                    },
                };

                let content = match fs::read_to_string(&path).await {
                    Ok(c) => c,
                    Err(err) => {
                        error!("unable to read file: {:?}", err);
                        continue
                    },
                };

                if parser.set_language(&lang).is_err() {
                    error!("Failed to set language for: {:?}", path);
                    continue;
                }

                let tree = match parser.parse(&content, None) {
                    Some(t) => t,
                    None => {
                        debug!("tree not found");
                        continue
                    }
                };

                let root_node = tree.root_node();

                let snippets = extract_snippets(&root_node, content.as_bytes(), ext).await;

                debug!("extracted snippets {:?}", snippets);

                for snippet in snippets {
                    yield snippet;
                }
            }
        })
    }

    pub fn run(self) -> Pin<Box<dyn Stream<Item = Snippet> + Send>> {
        debug!("started parsing files");

        let tx_clone = self.tx.clone();
        let clone_path = self.clone_path.clone();

        tokio::task::spawn_blocking(move || {
            Self::crawl_repo(tx_clone, clone_path);
        });

        let snippet_stream = self.parse_files_stream();

        snippet_stream
    }
}
