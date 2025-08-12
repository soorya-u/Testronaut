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

    let tensor_handler = tokio::spawn(async move {
        let mut tensor_client = TensorConn::new().await.unwrap();
        if let Err(e) = tensor_client.stream(rx).await {
            error!("unexpected error occured while streaming: {:?}", e)
        }
    });

    let mut snippet_stream = CodeParser::run(clone_path);

    while let Some(snippet) = snippet_stream.next().await {
        debug!("sending new stream snippet: {:?}", &snippet.snippet_name);

        if let Err(err) = tx.send(snippet).await {
            error!("Failed to send snippet: {}", err);
            break;
        }
    }

    drop(tx);

    tensor_handler.await?;

    Ok(())
}
