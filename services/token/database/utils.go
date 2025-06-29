package database

import "strings"

func GetDatabaseKey(provider string, keys ...string) string {
	keys = append([]string{"tokens", provider}, keys...)
	return strings.Join(keys, ":")
}
