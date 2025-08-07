use std::error::Error;

use tokio::sync::mpsc;
use tokio_stream::StreamExt;
use tracing::{debug, error};

use crate::{
    cmd::Cloner,
    models::{queue::QueuePayload, snippet::Snippet},
    parser::CodeParser,
    tensor::TensorConn,
    token,
};

pub async fn index_repository(payload: QueuePayload) -> Result<(), Box<dyn Error>> {
    debug!(
        "new payload recieved from {} by {} for {}",
        &payload.hostname, &payload.owner_name, &payload.repo_name
    );

    let cloner = Cloner::new(&payload.hostname, &payload.owner_name, &payload.repo_name);

    let token = token::get_token(
        &payload.hostname,
        &payload.owner_name,
        &payload.repo_name,
        payload.installation_id as u64,
    )
    .await?;

    cloner.clone_repo(token).await?;

    let (tx, rx) = mpsc::channel::<Snippet>(128);

    let clone_path = cloner.path.clone();

    let parser = CodeParser::new(clone_path);

    let mut snippet_stream = parser.run();

    while let Some(snippet) = snippet_stream.next().await {
        debug!("sending new stream snippet: {:?}", snippet);

        if let Err(err) = tx.send(snippet).await {
            error!("Failed to send snippet: {}", err);
            break;
        }
    }

    let mut tensor_client = TensorConn::new().await?;

    tensor_client.stream(rx).await
}
