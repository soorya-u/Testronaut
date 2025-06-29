package main

import (
	"log"

	"github.com/soorya-u/testronaut/testro-token/clients"
	"github.com/soorya-u/testronaut/testro-token/database"
	"github.com/soorya-u/testronaut/testro-token/handlers"
	"github.com/soorya-u/testronaut/testro-token/utils"
)

func main() {
	utils.LoadEnv()
	lis, port := utils.GetListener()

	db, err := database.Factory()
	if err != nil {
		log.Fatalf("Unable to initiate database: %v", err)
	}

	atr, err := clients.InitGithubAppTransport()
	if err != nil {
		log.Fatalf("Unable to initiate github creds: %v", err)
	}

	grpcServer := handlers.GetGrpcServer(db, atr)

	log.Println("Database gRPC Server started at PORT", port)

	if err := grpcServer.Serve(lis); err != nil {
		log.Fatalf("Unable to gRPC Server: %v", err)
	}
}
