mod generated;

use async_stream::stream;
use generated::{tensor_client::TensorClient, Chunk, Metadata};
use std::{env, error::Error};
use tokio::sync::mpsc::Receiver;
use tokio_stream::StreamExt;
use tokio_stream::{wrappers::ReceiverStream, Stream};
use tonic::transport::Channel;
use tracing::{debug, error};

use crate::models::snippet::Snippet;

pub struct TensorConn {
    client: TensorClient<Channel>,
}

impl TensorConn {
    pub async fn new() -> Result<Self, Box<dyn Error>> {
        let url_env = env::var("TENSOR_SERVICE_URL").unwrap();

        let client = TensorClient::connect(url_env).await?;

        Ok(Self { client })
    }

    pub async fn stream_chunks(rx: Receiver<Snippet>) -> impl Stream<Item = Chunk> {
        let mut stream = ReceiverStream::new(rx);

        stream! {
            while let Some(snippet) = stream.next().await {
                
                let content = snippet.snippet_content;
                
                let metadata = Some(Metadata {
                    name: Some(snippet.snippet_name),
                    r#type: Some(snippet.snippet_type),
                    start_line: Some(snippet.start_line_number as u64),
                    end_line: Some(snippet.end_line_number as u64),
                    extension: Some(snippet.snippet_extension)
                });

                debug!("streaming a new chunk to tensor service");

                yield Chunk { content, metadata };
            }
        }
    }

    pub async fn stream(&mut self, rx: Receiver<Snippet>) -> Result<(), Box<dyn Error>> {
        debug!("started streaming to tensor service");

        let streams = Self::stream_chunks(rx).await;

        let response = self.client.upsert_chunks(streams).await;

        match response {
            Ok(_) => {
                debug!("completed streaming snippet chunks");
                Ok(())
            }
            // TODO: Add Proper Logging
            Err(e) => {
                error!("something went wrong while streaming: {:?}", e.message());
                Err(format!(
                    "unable to upsert chunks. Code: {}, Message: {}",
                    e.code(),
                    e.message()
                )
                .into())
            }
        }
    }
}
