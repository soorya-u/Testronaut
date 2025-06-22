mod cmd;
mod crawler;
mod database;
mod utils;

use dotenvy::dotenv;
use futures_util::stream::StreamExt;
use lapin::{options::*, types::FieldTable, Connection, ConnectionProperties};
use std::env;
use std::error::Error;
use tokio;
use tracing::{error, info};
use tracing_subscriber;

#[tokio::main]
async fn main() -> Result<(), Box<dyn Error>> {
    dotenv().ok();

    if env::var("RUST_LOG").is_err() {
        env::set_var("RUST_LOG", "info");
    }

    tracing_subscriber::fmt::init();

    let addr = env::var("RABBITMQ_URL").unwrap_or_else(|_| "amqp://127.0.0.1:5672/%2f".into());
    let queue_name = env::var("RABBITMQ_QUEUE_NAME").unwrap_or_else(|_| "crawler_queue".into());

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
            Ok(delivery) => {
                let data = String::from_utf8_lossy(&delivery.data);
                info!("Received: {}", data);
                delivery.ack(BasicAckOptions::default()).await?;
            }
            Err(error) => {
                error!("Error receiving message: {:?}", error);
            }
        }
    }

    Ok(())
}
