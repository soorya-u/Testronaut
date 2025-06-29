package handlers

import (
	"context"
	"fmt"

	pb "github.com/soorya-u/testronaut/testro-token/generated"
)

func (s *server) Set(_ context.Context, payload *pb.TokenRequest) (*pb.TokenResponse, error) {
	return nil, fmt.Errorf("")
}
