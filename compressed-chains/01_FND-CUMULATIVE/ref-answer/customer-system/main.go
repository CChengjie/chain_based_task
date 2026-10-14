package main

import (
	"context"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

var buildVersion = "city311-development"

func run(ctx context.Context, args []string, getenv func(string) string, output io.Writer) int {
	if len(args) == 1 && args[0] == "version" {
		fmt.Fprintln(output, buildVersion)
		return 0
	}
	settings, valid := readConfig(getenv, output)
	if !valid {
		return 1
	}
	storage, err := openStore(settings.DatabaseURL)
	if err != nil {
		fmt.Fprintln(output, `{"level":"error","component":"bootstrap","event":"database_initialization_failed"}`)
		return 1
	}
	lifecycle, cancel := context.WithCancel(context.Background())
	defer cancel()
	application := newApplication(settings, storage, output)
	server := &http.Server{Handler: application, DisableGeneralOptionsHandler: true, ReadHeaderTimeout: 3 * time.Second, ReadTimeout: 5 * time.Second, WriteTimeout: 6 * time.Second, IdleTimeout: 30 * time.Second, MaxHeaderBytes: 16384, ErrorLog: log.New(io.Discard, "", 0), BaseContext: func(net.Listener) context.Context { return lifecycle }}
	listener, err := net.Listen("tcp", settings.Addr)
	if err != nil {
		fmt.Fprintln(output, `{"level":"error","component":"bootstrap","event":"listen_failed"}`)
		return 1
	}
	go storage.maintain(lifecycle)
	finished := make(chan error, 1)
	go func() { finished <- server.Serve(listener) }()
	select {
	case <-ctx.Done():
	case <-finished:
	}
	shutdown, stop := context.WithTimeout(context.Background(), 7*time.Second)
	defer stop()
	server.Shutdown(shutdown)
	server.Close()
	cancel()
	closed := make(chan struct{})
	go func() { storage.db.Close(); close(closed) }()
	select {
	case <-closed:
	case <-time.After(500 * time.Millisecond):
	}
	return 0
}

func main() {
	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGTERM, syscall.SIGINT)
	defer stop()
	os.Exit(run(ctx, os.Args[1:], os.Getenv, os.Stdout))
}
