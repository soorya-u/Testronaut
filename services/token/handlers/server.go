package handlers

import (
	"github.com/bradleyfalzon/ghinstallation/v2"
	"github.com/soorya-u/testronaut/testro-token/database"
	pb "github.com/soorya-u/testronaut/testro-token/generated"

	"google.golang.org/grpc"
)

type server struct {
	db        database.Database
	githubAtr *ghinstallation.AppsTransport
	pb.UnimplementedTokenServer
}

func GetGrpcServer(db database.Database, atr *ghinstallation.AppsTransport) *grpc.Server {
	// TODO: Create a Secure Connection
	grpcServer := grpc.NewServer()
	pb.RegisterTokenServer(grpcServer, &server{db: db, githubAtr: atr})
	return grpcServer
}
