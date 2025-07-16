#!/bin/bash

PROTO_DIR=protos
GO_GENERATED_DIR=services/token/generated
PYTHON_GENERATED_DIR=services/tensor/src/testro_tensor/generated

PYTHON=false
GO=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        -python)
            PYTHON=true
            ;;
        -go)
            GO=true
            ;;
        *)
            echo "Unknown option: $1"
            ;;
    esac
    shift
done

if [ "$PYTHON" = true ]; then
    echo "Generating Python Code"

    mkdir -p "$PYTHON_GENERATED_DIR"

    python -m grpc_tools.protoc \
        -I"$PROTO_DIR" \
        --python_out="$PYTHON_GENERATED_DIR" \
        --grpc_python_out="$PYTHON_GENERATED_DIR" \
        --mypy_out="$PYTHON_GENERATED_DIR" \
        "$PROTO_DIR"/tensor.proto

    # Fixing Import

    GRPC_FILE="$PYTHON_GENERATED_DIR/tensor_pb2_grpc.py"

    if [ -f "$GRPC_FILE" ]; then
        sed -i 's/import tensor_pb2 as tensor__pb2/from . import tensor_pb2 as tensor__pb2/g' "$GRPC_FILE"
    fi

    # Adding __init__.py file
    INIT_CONTENT="from .tensor_pb2 import ChunkRequest, Chunk, ChunkBatch
from .tensor_pb2_grpc import TensorServicer, add_TensorServicer_to_server as add_service_to_server"

    echo "$INIT_CONTENT" > "$PYTHON_GENERATED_DIR/__init__.py"

fi


if [ "$GO" = true ]; then

    echo "Generating Python Code"

    mkdir -p $GO_GENERATED_DIR

    protoc \
        --go_out=$GO_GENERATED_DIR \
        --go-grpc_out=$GO_GENERATED_DIR \
        --go_opt=paths=import \
        --go-grpc_opt=paths=import \
        $PROTO_DIR/*.proto
fi
