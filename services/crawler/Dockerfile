FROM rust:1.87-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y \
  pkg-config \
  libssl-dev \
  build-essential \
  && rm -rf /var/lib/apt/lists/*

COPY . .

RUN cargo build --release

FROM scratch AS prod

WORKDIR /app

COPY --from=builder /app/target/release/testro-crawler ./main

ENTRYPOINT [ "./main" ]