use std::{env, error::Error, str::FromStr};

pub mod generated;

use generated::{token_client::TokenClient, TokenRequest};
use tonic::transport::Uri;

pub async fn get_token(
    hostname: &str,
    owner_name: &str,
    repository_name: &str,
    installation_id: u64,
) -> Result<String, Box<dyn Error>> {
    let url_env = env::var("TOKEN_SERVICE_URL").unwrap();

    let token_service_url = Uri::from_str(&url_env).unwrap();

    let mut client = TokenClient::connect(token_service_url).await?;

    let request = tonic::Request::new(TokenRequest {
        hostname: Some(hostname).filter(|h| !h.is_empty()).map(Into::into),
        installation_id: installation_id as i64,
        owner_name: owner_name.into(),
        repository_name: repository_name.into(),
    });

    let res = client.get_github_token(request).await?.into_inner();

    return Ok(res.token);
}
