param (
    [switch]$Python,
    [switch]$Go
)

$PROTO_DIR = "protos"
$GO_GENERATED_DIR = "services\token\generated"
$PYTHON_GENERATED_DIR = "services\tensor\src\testro_tensor\generated"

if($Go) {

  Write-Output "Generating Golang Code"

  New-Item -ItemType Directory -Force -Path $GO_GENERATED_DIR > $null 2>&1

  protoc `
    --proto_path=$PROTO_DIR `
    --go_out=$GO_GENERATED_DIR --go_opt=paths=source_relative `
    --go-grpc_out=$GO_GENERATED_DIR --go-grpc_opt=paths=source_relative `
    $PROTO_DIR\*.proto

}

if ($Python) {

  Write-Output "Generating Python Code"

  New-Item -ItemType Directory -Force -Path $PYTHON_GENERATED_DIR > $null 2>&1

  python -m grpc_tools.protoc `
    -I $PROTO_DIR `
    --python_out=$PYTHON_GENERATED_DIR `
    --grpc_python_out=$PYTHON_GENERATED_DIR `
    --mypy_out=$PYTHON_GENERATED_DIR `
    $PROTO_DIR\tensor.proto

  # Fix Import Issue
  $grpcFile = Join-Path $PYTHON_GENERATED_DIR "tensor_pb2_grpc.py"
  (Get-Content $grpcFile) -replace 'import tensor_pb2 as tensor__pb2', 'from . import tensor_pb2 as tensor__pb2' | Set-Content $grpcFile

  # Add __init__.py file
  $initPath = Join-Path $PYTHON_GENERATED_DIR "__init__.py"

  $initContent = @"
from .tensor_pb2 import ChunkRequest, Chunk, ChunkBatch, Metadata
from .tensor_pb2_grpc import TensorServicer, add_TensorServicer_to_server as add_service_to_server
"@

  Set-Content -Path $initPath -Value $initContent -Force

}

