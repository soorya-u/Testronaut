package database

import (
	"os"
	"time"
)

type Database interface {
	Set(key string, val string, ttl time.Duration) (bool, error)
	Get(key string) (string, error)
	Delete(key string) (bool, error)
}

func Factory() (Database, error) {

	databaseUrl := os.Getenv("CACHE_DATABASE_URL")
	return createRedisDatabase(databaseUrl)

}
