FROM rust:1.87-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y \
  musl-tools \
  pkg-config \
  build-essential \
  protobuf-compiler \
  perl \
  cmake \
  curl \
  gcc-multilib \
  g++ \
  && rustup target add x86_64-unknown-linux-musl \
  && rm -rf /var/lib/apt/lists/*

ENV OPENSSL_STATIC=1

COPY . .

RUN cargo build --release --target x86_64-unknown-linux-musl --features docker

FROM alpine:3.20 AS prod

WORKDIR /app

RUN apk add --no-cache git

COPY --from=builder /app/target/x86_64-unknown-linux-musl/release/testro-crawler ./main

ENTRYPOINT ["./main"]
