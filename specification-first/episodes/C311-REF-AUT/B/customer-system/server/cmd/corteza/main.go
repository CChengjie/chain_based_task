package main

import (
	"context"
	"fmt"
	"os"
	"os/signal"
	"syscall"

	"github.com/cortezaproject/corteza/server/app"
	"github.com/cortezaproject/corteza/server/pkg/version"
)

func main() {
	if len(os.Args) == 2 && os.Args[1] == "version" {
		fmt.Println(version.Version)
		return
	}

	// Provisions 15.1, 15.2 and 15.4: a subcommand runs its work and exits without opening the
	// HTTP listener.
	if app.IsCommand(os.Args[1:]) {
		ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
		defer stop()
		// Provision 15.5: the process exits with a non-zero status where its work did not complete.
		os.Exit(app.RunCommand(ctx, os.Args[1:]))
	}

	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()
	if err := app.Run(ctx); err != nil {
		os.Exit(1)
	}
}
