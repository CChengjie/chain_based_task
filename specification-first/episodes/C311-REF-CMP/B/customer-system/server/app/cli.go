package app

// Command-line operations: Section 15.

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"os"
	"slices"
	"strings"

	_ "github.com/lib/pq"
)

// RunCommand serves provisions 15.1 and 15.2. Provision 15.4 is why this path exists at all: no
// listener is opened. Provision 15.6 sends every diagnostic to standard error, so that standard
// output carries nothing but the export of provision 15.1.
func RunCommand(ctx context.Context, arguments []string) int {
	logger := NewJSONLogger(os.Stderr)

	config, err := LoadConfig()
	if err != nil {
		var configError *ConfigError
		if asConfigError(err, &configError) {
			logger.Event("error", "bootstrap", "config_invalid", map[string]any{"input": configError.Input})
		}
		return 1
	}

	database, err := sql.Open("postgres", config.DatabaseURL)
	if err != nil {
		logger.Event("error", "bootstrap", "config_invalid", map[string]any{"input": "DATABASE_URL"})
		return 1
	}
	defer database.Close()

	server, err := newCommandService(ctx, database, config, logger)
	if err != nil {
		logger.Event("error", "command", "store_unavailable", map[string]any{"error_type": errorType(err)})
		return 1
	}

	switch arguments[0] {
	case "export":
		if len(arguments) != 2 {
			logger.Event("error", "command", "usage", map[string]any{
				"expected": "export <entity>", "entities": exportEntityNames()})
			return 1
		}
		entity := arguments[1]
		// Provision 15.3: the same entity check the HTTP equivalent applies.
		if !slices.Contains(exportEntities, entity) {
			logger.Event("error", "command", "unknown_entity", map[string]any{
				"entity": entity, "entities": exportEntityNames()})
			return 1
		}
		// Provision 15.7: the export's field sets are the annex's, which carry no stored secret.
		if err := server.exportToWriter(ctx, entity, os.Stdout); err != nil {
			logger.Event("error", "command", "export_failed", map[string]any{"error_type": errorType(err)})
			return 1
		}
		return 0

	case "import":
		if len(arguments) != 2 {
			logger.Event("error", "command", "usage", map[string]any{"expected": "import <file>"})
			return 1
		}
		path := arguments[1]
		payload, err := os.ReadFile(path)
		if err != nil {
			// Provisions 2.7 and 15.7: the diagnostic names the failure, not the absolute path the
			// operating system reports in its error string.
			logger.Event("error", "command", "document_unreadable", nil)
			return 1
		}
		document, syntaxFailure := parseResidentImportEnvelope(payload)
		if syntaxFailure != nil {
			logger.Event("error", "command", "document_invalid", map[string]any{
				"field": syntaxFailure.Field, "code": syntaxFailure.Code})
			return 1
		}
		// Provision 15.3: the same resident-import path the HTTP operation uses.
		outcome, failure := server.runResidentImport(ctx, document, EventActor{Type: "system"}, "command-line")
		if failure != nil {
			logger.Event("error", "command", "import_failed", map[string]any{
				"code": failure.Code, "position": failure.Position,
				"field": failure.Field, "validation_code": failure.Detail})
			// Provision 15.5.
			return 1
		}
		encoder := json.NewEncoder(os.Stdout)
		encoder.SetIndent("", "  ")
		if err := encoder.Encode(outcome); err != nil {
			return 1
		}
		return 0
	}

	logger.Event("error", "command", "unknown_subcommand", map[string]any{
		"subcommand": arguments[0], "known": "export, import"})
	return 1
}

// IsCommand reports whether the arguments name a command-line subcommand rather than a server start.
func IsCommand(arguments []string) bool {
	if len(arguments) == 0 {
		return false
	}
	return arguments[0] == "export" || arguments[0] == "import"
}

// newCommandService builds just enough of the application for a subcommand: the data-access layer,
// the accepted system's store, and the event publisher. No listener is opened (provision 15.4).
func newCommandService(ctx context.Context, database *sql.DB, config Config, logger *JSONLogger) (*service, error) {
	publisher := NewEventPublisher(database, logger)
	dal := NewDAL(publisher)
	if err := dal.RegisterConnection("primary", database); err != nil {
		return nil, err
	}
	if err := publisher.Prepare(ctx); err != nil {
		return nil, err
	}
	if err := dal.Prepare(ctx); err != nil {
		return nil, err
	}
	if err := declareProductModels(ctx, dal); err != nil {
		return nil, err
	}
	return &service{
		logger:   logger,
		config:   config,
		city:     NewCityStore(database),
		dal:      dal,
		events:   publisher,
		consumer: newRecordingSubscriber(),
		tokens:   newPageTokens(config.SessionSecret),
	}, nil
}

func asConfigError(err error, target **ConfigError) bool {
	if candidate, ok := err.(*ConfigError); ok {
		*target = candidate
		return true
	}
	return false
}

func usage() string {
	return strings.Join([]string{
		"corteza-server version",
		"corteza-server export <" + strings.Join(exportEntities, "|") + ">",
		"corteza-server import <file>",
	}, "\n")
}

var _ = fmt.Sprintf
