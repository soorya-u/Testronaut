package clients

import (
	"fmt"
	"net/http"
	"os"
	"strconv"

	"github.com/bradleyfalzon/ghinstallation/v2"
)

func InitGithubAppTransport() (*ghinstallation.AppsTransport, error) {

	envAppId := os.Getenv("GITHUB_APP_ID")
	privateKeyPath := os.Getenv("GITHUB_PRIVATE_KEY_PATH")
	privateKey := os.Getenv("GITHUB_PRIVATE_KEY")

	if envAppId == "" {
		return nil, fmt.Errorf("unable to load github app id")
	}

	if privateKeyPath != "" {
		privateKeyContent, err := os.ReadFile(privateKeyPath)
		if err != nil {
			return nil, fmt.Errorf("cannot load private file: %v", err)
		}
		privateKey = string(privateKeyContent)
	}

	if privateKey == "" {
		return nil, fmt.Errorf("unable to load github private key")
	}

	appId, err := strconv.Atoi(envAppId)
	if err != nil {
		return nil, fmt.Errorf("invalid github app id: %v", err)
	}

	return ghinstallation.NewAppsTransport(http.DefaultTransport, int64(appId), []byte(privateKey))

}
