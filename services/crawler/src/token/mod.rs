use std::{env, error::Error};

mod generated;

use generated::{token_client::TokenClient, TokenRequest};
use tracing::debug;

pub async fn get_token(
    hostname: &str,
    owner_name: &str,
    repository_name: &str,
    installation_id: u64,
) -> Result<String, Box<dyn Error>> {
    debug!(
        "getting token from token service with host {}, owner: {}, repo: {}",
        hostname, owner_name, repository_name
    );

    let url_env = env::var("TOKEN_SERVICE_URL").unwrap();

    let channel = tonic::transport::Channel::from_shared(url_env)?.connect().await?;

    let mut client = TokenClient::new(channel);

    let request = tonic::Request::new(TokenRequest {
        hostname: Some(hostname).filter(|h| !h.is_empty()).map(Into::into),
        installation_id: installation_id as i64,
        owner_name: owner_name.into(),
        repository_name: repository_name.into(),
    });

    let res = client.get_github_token(request).await?.into_inner();

    debug!(
        "token recieved from token service with host {}, owner: {}, repo: {}",
        hostname, owner_name, repository_name
    );

    return Ok(res.token);
}
