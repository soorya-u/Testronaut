package handlers

import (
	"github.com/soorya-u/testronaut/testro-token/database"
	pb "github.com/soorya-u/testronaut/testro-token/generated"

	"google.golang.org/grpc"
)

type server struct {
	db database.Database
	pb.UnimplementedTokenServer
}

func GetGrpcServer(db database.Database) *grpc.Server {
	grpcServer := grpc.NewServer()
	pb.RegisterTokenServer(grpcServer, &server{db: db})
	return grpcServer
}
