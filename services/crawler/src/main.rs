mod cmd;
mod models;
mod parser;
mod tensor;
mod token;
mod utils;
mod worker;

use dotenvy::dotenv;
use futures_util::stream::StreamExt;
use lapin::{options::*, types::FieldTable, Connection, ConnectionProperties};
use std::env;
use std::error::Error;
use tokio;
use tracing::{debug, error, info};
use tracing_subscriber::{self, fmt, layer::SubscriberExt, util::SubscriberInitExt, EnvFilter};

use models::queue::QueuePayload;
use worker::indexer;

#[tokio::main]
async fn main() -> Result<(), Box<dyn Error>> {
    dotenv().ok();

    let env_filter = if env::var("RUST_LOG").is_ok() {
        EnvFilter::from_default_env()
    } else {
        let log_level = env::var("LOG_LEVEL").unwrap_or("info".to_string());
        EnvFilter::new(format!("testro_crawler={}", log_level))
    };

    tracing_subscriber::registry()
        .with(env_filter)
        .with(fmt::layer())
        .init();

    let addr = env::var("RABBITMQ_URL").unwrap_or("amqp://127.0.0.1:5672/%2f".into());
    let queue_name = env::var("RABBITMQ_QUEUE_NAME").unwrap_or("crawler_queue".into());

    let conn = Connection::connect(&addr, ConnectionProperties::default()).await?;
    info!("Connected to RabbitMQ");

    let channel = conn.create_channel().await?;
    info!("Channel created");

    let queue = channel
        .queue_declare(
            &queue_name,
            QueueDeclareOptions::default(),
            FieldTable::default(),
        )
        .await?;
    info!("Declared queue {:?}", queue);

    let mut consumer = channel
        .basic_consume(
            &queue_name,
            "",
            BasicConsumeOptions::default(),
            FieldTable::default(),
        )
        .await?;

    info!("Waiting for messages...");

    while let Some(delivery) = consumer.next().await {
        match delivery {
            Ok(delivery) => match serde_json::from_slice::<QueuePayload>(&delivery.data) {
                Ok(payload) => match indexer::index_repository(payload).await {
                    Ok(_) => {
                        debug!("repository indexing successfull!");
                        delivery.ack(BasicAckOptions::default()).await?;
                    }
                    Err(e) => error!("unable to index the repository: {:?}", e),
                },

                Err(e) => {
                    error!("Failed to parse message: {:?}", e);
                }
            },
            Err(error) => {
                error!("Error receiving message: {:?}", error);
            }
        }
    }

    Ok(())
}
