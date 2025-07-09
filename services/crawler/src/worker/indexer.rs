use std::error::Error;

use tokio::sync::mpsc;
use tokio_stream::wrappers::ReceiverStream;

use crate::{
    cmd::Cloner,
    models::{queue::QueuePayload, snippet::Snippet},
    parser::CodeParser,
    token,
};

pub async fn index_repository(payload: QueuePayload) -> Result<(), Box<dyn Error>> {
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

    parser.run(tx).await;

    let mut stream = ReceiverStream::new(rx);

    Ok(())
}
