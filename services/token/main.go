package main

import (
	"os"

	"github.com/soorya-u/testronaut/testro-token/clients"
	"github.com/soorya-u/testronaut/testro-token/database"
	"github.com/soorya-u/testronaut/testro-token/handlers"
	"github.com/soorya-u/testronaut/testro-token/utils"
)

func main() {
	utils.LoadEnv()
	lis, port := utils.GetListener()

	logger := utils.GetLoggerInstance()

	db, err := database.Factory()
	if err != nil {
		logger.Error("Unable to initiate database", "error", err)
		os.Exit(1)
	}

	atr, err := clients.InitGithubAppTransport()
	if err != nil {
		logger.Error("Unable to initiate github creds", "error", err)
		os.Exit(1)
	}

	grpcServer := handlers.GetGrpcServer(db, atr)

	logger.Info("Token gRPC Server started", "port", port)

	if err := grpcServer.Serve(lis); err != nil {
		logger.Error("Unable to gRPC Server", "error", err)
		os.Exit(1)
	}
}
