package handlers

import (
	"context"
	"fmt"
	"net/http"
	"net/url"
	"time"

	"github.com/google/go-github/v29/github"
	"github.com/soorya-u/testronaut/testro-token/database"
	pb "github.com/soorya-u/testronaut/testro-token/generated"
	"github.com/soorya-u/testronaut/testro-token/utils"
)

func (s *server) GetGithubToken(ctx context.Context, payload *pb.TokenRequest) (*pb.TokenResponse, error) {

	logger := utils.GetLoggerInstance()

	logger.Debug("recieved github token request")

	hostname := payload.GetHostname()
	ownerName := payload.GetOwnerName()
	repoName := payload.GetRepositoryName()
	installationId := payload.GetInstallationId()

	provider := hostname
	if provider == "" {
		provider = "github.com"
	}

	key := database.GetDatabaseKey(
		provider,
		ownerName,
		repoName,
		fmt.Sprint(installationId),
	)

	if token, err := s.db.Get(key); err != nil {
		logger.Debug("error getting redis data", "error", err)
	} else if token != "" {
		logger.Debug("redis token cache hit. sending back the cached value")
		return &pb.TokenResponse{
			Token: token,
		}, nil
	}

	atr := *s.githubAtr

	client := github.NewClient(&http.Client{Transport: &atr})

	if provider != "github.com" {
		u, err := url.Parse("https://" + hostname)
		if err != nil {
			return nil, fmt.Errorf("invalid hostname")
		}

		enterpriseUrl := u.String()

		atr.BaseURL = enterpriseUrl
		client, err = github.NewEnterpriseClient(enterpriseUrl, enterpriseUrl, &http.Client{Transport: &atr})
		if err != nil {
			logger.Error("unable to create enterprise client", "error", err)
			return nil, fmt.Errorf("unable to create enterprise client: %v", err)
		}
	}

	response, _, err := client.Apps.CreateInstallationToken(ctx, installationId, nil)
	if err != nil {
		logger.Error("unable to create installation token", "error", err)
		return nil, fmt.Errorf("unable to create installation token: %v", err)
	}

	if response.GetToken() == "" || response.GetExpiresAt().IsZero() {
		logger.Error("no token or expiry available")
		return nil, fmt.Errorf("no token or expiry available")
	}

	token := response.GetToken()
	logger.Debug("recieved token from github")

	// Adding 5 minutes to make sure the token doesnt expire after cached token has been sent to other services
	expiry := response.GetExpiresAt().Sub(time.Now().Add(time.Minute * 5))

	s.db.Set(key, token, expiry)

	return &pb.TokenResponse{
		Token: token,
	}, nil

}
