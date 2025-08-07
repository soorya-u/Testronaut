package utils

import (
	"log/slog"
	"os"
	"strings"
	"sync"
)

var (
	instance *slog.Logger
	once     sync.Once
)

func GetLoggerInstance() *slog.Logger {
	once.Do(getLogger)
	return instance
}

func getLogger() {

	level := getLogLevel()

	debugHandler := slog.NewTextHandler(os.Stdout, &slog.HandlerOptions{
		Level: level,
	})

	debugLogger := slog.New(debugHandler)

	instance = debugLogger
}

func getLogLevel() slog.Level {
	logLevel := strings.ToLower(os.Getenv("LOG_LEVEL"))

	switch logLevel {
	case "error":
		return slog.LevelError

	case "warn":
		return slog.LevelWarn

	case "debug":
		return slog.LevelDebug

	case "info":
		return slog.LevelInfo

	default:
		slog.Warn("Unknown LOG_LEVEL, falling back to 'info'", "provided", logLevel)
		return slog.LevelInfo
	}
}
