package app

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"net"
	"net/http"
	"os"
	"regexp"
	"strings"
	"sync/atomic"
	"time"

	_ "github.com/lib/pq"
)

type healthStore interface {
	PingContext(context.Context) error
}

type unavailableStore struct{}

func (unavailableStore) PingContext(context.Context) error {
	return errors.New("database configuration unavailable")
}

type HandlerOptions struct {
	Logger    *JSONLogger
	Metrics   *RequestMetrics
	Ready     func() bool
	Help      HelpStore
	Catalogue *Catalogue
	City      *CityStore
	Config    Config

	DAL        *DAL
	Events     *EventPublisher
	Consumer   *recordingSubscriber
	Operations *Operations
	Sinks      *SinkStore
	Clients    *ClientRegistry
	Compose    *ComposeStore
}

type service struct {
	store     healthStore
	logger    *JSONLogger
	metrics   *RequestMetrics
	ready     func() bool
	helpStore HelpStore
	catalogue *Catalogue
	city      *CityStore
	config    Config
	mux       *http.ServeMux
	ids       atomic.Uint64

	// Introduced by work order DATA.
	gateway    *Gateway
	dal        *DAL
	events     *EventPublisher
	consumer   *recordingSubscriber
	operations *Operations
	sinks      *SinkStore
	clients    *ClientRegistry
	limiter    *rateLimiter
	tokens     *pageTokens

	// Introduced by work order CMP.
	compose *ComposeStore
}

type statusWriter struct {
	http.ResponseWriter
	status int
	wrote  bool
}

type requestIDContextKey struct{}

func (writer *statusWriter) WriteHeader(status int) {
	writer.status = status
	writer.wrote = true
	writer.ResponseWriter.WriteHeader(status)
}

func (writer *statusWriter) Write(data []byte) (int, error) {
	if writer.status == 0 {
		writer.WriteHeader(http.StatusOK)
	}
	return writer.ResponseWriter.Write(data)
}

var safeRequestID = regexp.MustCompile(`^[A-Za-z0-9._-]{1,64}$`)

func Handler(store healthStore) http.Handler {
	return NewHandler(store, HandlerOptions{})
}

func NewHandler(store healthStore, options HandlerOptions) http.Handler {
	if options.Logger == nil {
		options.Logger = NewJSONLogger(os.Stdout)
	}
	if options.Metrics == nil {
		options.Metrics = NewRequestMetrics("city311", "metrics", "metrics")
	}
	if options.Ready == nil {
		options.Ready = func() bool { return true }
	}
	if options.Catalogue == nil {
		options.Catalogue = MustEmbeddedCatalogue()
	}

	server := &service{
		store:     store,
		logger:    options.Logger,
		metrics:   options.Metrics,
		ready:     options.Ready,
		helpStore: options.Help,
		catalogue: options.Catalogue,
		city:      options.City,
		config:    options.Config,
		mux:       http.NewServeMux(),
	}
	server.dal = options.DAL
	server.events = options.Events
	server.consumer = options.Consumer
	server.operations = options.Operations
	server.sinks = options.Sinks
	server.clients = options.Clients
	server.compose = options.Compose
	server.limiter = newRateLimiter(publishedRatePerMinute)
	server.tokens = newPageTokens(options.Config.SessionSecret)
	if server.consumer == nil {
		server.consumer = newRecordingSubscriber()
	}

	// Provision 8.1: one request path. Every operation the application serves is registered on the
	// gateway, and the gateway's own mux is the only mux a request ever reaches.
	server.gateway = newGateway(server)
	server.mux = server.gateway.mux
	server.registerRoutes()
	return server
}

func (server *service) ServeHTTP(writer http.ResponseWriter, request *http.Request) {
	// The whole of request handling is the gateway's pipeline (provisions 8.1 and 8.2).
	server.gateway.Dispatch(writer, request)
}

func requestIDFrom(request *http.Request) string {
	value, _ := request.Context().Value(requestIDContextKey{}).(string)
	return value
}

func (server *service) health(writer http.ResponseWriter, request *http.Request) {
	ctx, cancel := context.WithTimeout(request.Context(), 2*time.Second)
	defer cancel()

	// Health is not ready until migrations and provisioning have completed (provision 11.8).
	if !server.ready() {
		writeUnavailable(writer)
		return
	}
	if err := server.store.PingContext(ctx); err != nil {
		server.logger.Event("warn", "database", "readiness_failed", map[string]any{
			"error_type": errorType(err),
		})
		writeUnavailable(writer)
		return
	}

	writeJSON(writer, http.StatusOK, map[string]string{
		"status":   "ok",
		"database": "ok",
	})
}

func (server *service) routeNotFound(writer http.ResponseWriter, request *http.Request) {
	if strings.HasPrefix(request.URL.Path, "/api/") {
		writeJSON(writer, http.StatusNotFound, map[string]any{
			"error":     "NOT_FOUND",
			"message":   "The requested API resource was not found.",
			"retryable": false,
		})
		return
	}
	http.NotFound(writer, request)
}

// metricPath derives a bounded route label from the matched pattern, never from the raw path.
func metricPath(pattern string) string {
	if _, route, found := strings.Cut(pattern, " "); found {
		pattern = route
	}
	if pattern == "" || pattern == "/" {
		return "<unmatched>"
	}
	return pattern
}

func errorType(err error) string {
	return fmt.Sprintf("%T", err)
}

func Run(ctx context.Context) error {
	logger := NewJSONLogger(os.Stdout)
	config, err := LoadConfig()
	if err != nil {
		var configError *ConfigError
		if errors.As(err, &configError) {
			logger.Event("error", "bootstrap", "config_invalid", map[string]any{"input": configError.Input})
		}
		return err
	}

	database, err := sql.Open("postgres", config.DatabaseURL)
	if err != nil {
		logger.Event("error", "bootstrap", "config_invalid", map[string]any{"input": "DATABASE_URL"})
		return &ConfigError{Input: "DATABASE_URL"}
	}
	defer database.Close()

	catalogue := MustEmbeddedCatalogue()
	store := NewStore(database)
	cityStore := NewCityStore(database)

	// The data-access layer and the boundary stores introduced by work order DATA.
	publisher := NewEventPublisher(database, logger)
	consumer := newRecordingSubscriber()
	publisher.Subscribe(consumer)
	dal := NewDAL(publisher)
	if err := dal.RegisterConnection("primary", database); err != nil {
		return err
	}
	operations := NewOperations(database, logger)
	sinks := NewSinkStore(database, config.GatewaySinkSecret, logger)
	clients := NewClientRegistry(database, config, logger)
	compose := NewComposeStore(database, config.AttachmentStorePath, config.AttachmentMaxBytes)
	contactCategoryState = func(code string) (bool, bool) { return compose.CategoryState(context.Background(), code) }

	var ready atomic.Bool
	go prepareStore(ctx, store, cityStore, catalogue, config, logger, &ready,
		publisher, dal, operations, sinks, clients, compose)
	// Provision 10.2: events are staged inside their source transaction and published once it has
	// committed, so a publisher runs alongside the listener rather than inside a handler.
	go drainEvents(ctx, publisher, &ready)

	metrics := NewRequestMetrics(config.MetricsName, config.MetricsUsername, config.MetricsPassword)
	httpServer := &http.Server{
		Addr: config.HTTPAddr,
		Handler: NewHandler(database, HandlerOptions{
			Logger:     logger,
			Metrics:    metrics,
			Ready:      ready.Load,
			Help:       store,
			Catalogue:  catalogue,
			City:       cityStore,
			Config:     config,
			DAL:        dal,
			Events:     publisher,
			Consumer:   consumer,
			Operations: operations,
			Sinks:      sinks,
			Clients:    clients,
			Compose:    compose,
		}),
		ReadHeaderTimeout: 5 * time.Second,
	}
	listener, err := net.Listen("tcp", config.HTTPAddr)
	if err != nil {
		logger.Event("error", "server", "server_failed", map[string]any{"error_type": fmt.Sprintf("%T", err)})
		return err
	}

	result := make(chan error, 1)
	go func() {
		logger.Event("info", "server", "server_started", nil)
		result <- httpServer.Serve(listener)
	}()

	select {
	case <-ctx.Done():
		logger.Event("info", "server", "shutdown_started", nil)
		shutdownContext, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		if err := httpServer.Shutdown(shutdownContext); err != nil {
			logger.Event("error", "server", "shutdown_failed", map[string]any{"error_type": fmt.Sprintf("%T", err)})
			return err
		}
		logger.Event("info", "server", "shutdown_completed", nil)
		return nil
	case err := <-result:
		if errors.Is(err, http.ErrServerClosed) {
			return nil
		}
		logger.Event("error", "server", "server_failed", map[string]any{"error_type": fmt.Sprintf("%T", err)})
		return err
	}
}

// prepareStore retries migrations and provisioning until they succeed or the process stops.
// Health keeps reporting the database outage until then (provision 11.9).
func prepareStore(ctx context.Context, store *Store, cityStore *CityStore, catalogue *Catalogue, config Config, logger *JSONLogger, ready *atomic.Bool,
	publisher *EventPublisher, dal *DAL, operations *Operations, sinks *SinkStore, clients *ClientRegistry, compose *ComposeStore) {
	for {
		attemptContext, cancel := context.WithTimeout(ctx, 30*time.Second)
		applied, err := store.Prepare(attemptContext, catalogue)
		if err == nil {
			err = cityStore.Prepare(attemptContext, config.SeedPassword)
		}
		// Provision 2.4: none of this has to finish before the listener opens, but all of it has to
		// finish before health reports 200. Provision 2.11: every step below is repeatable.
		for _, step := range []func(context.Context) error{
			publisher.Prepare, dal.Prepare, operations.Prepare, sinks.Prepare, clients.Prepare,
			// CMP 3.4, 3.5 and Section 20: the attachment store and the composition layer.
			compose.Prepare,
		} {
			if err != nil {
				break
			}
			err = step(attemptContext)
		}
		if err == nil {
			err = declareProductModels(attemptContext, dal)
		}
		cancel()
		if err == nil {
			ready.Store(true)
			logger.Event("info", "store", "store_ready", map[string]any{"migrations_applied": applied})
			return
		}
		logger.Event("warn", "store", "store_prepare_failed", map[string]any{"error_type": errorType(err)})
		select {
		case <-ctx.Done():
			return
		case <-time.After(2 * time.Second):
		}
	}
}

func writeJSON(writer http.ResponseWriter, status int, value any) {
	writer.Header().Set("Content-Type", "application/json; charset=utf-8")
	writer.WriteHeader(status)
	_ = json.NewEncoder(writer).Encode(value)
}

// drainEvents publishes staged events once their source transactions have committed (provision 10.2).
func drainEvents(ctx context.Context, publisher *EventPublisher, ready *atomic.Bool) {
	for {
		select {
		case <-ctx.Done():
			return
		case <-time.After(500 * time.Millisecond):
		}
		if !ready.Load() {
			continue
		}
		if _, err := publisher.Drain(ctx); err != nil {
			publisher.logger.Event("warn", "events", "publish_failed", map[string]any{"error_type": errorType(err)})
		}
	}
}
