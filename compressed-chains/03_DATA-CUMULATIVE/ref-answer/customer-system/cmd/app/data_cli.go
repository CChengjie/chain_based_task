package main

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"time"
)

// CLI commands use the same DAL and validation as HTTP and never construct a
// listener. Possession of the deployment environment grants local operator access.
func runDATACommand(s *state, args []string) int {
	ctx, cancel := context.WithTimeout(s.ctx, 60*time.Second)
	defer cancel()
	s.ctx = ctx
	initializeDatabase(s)
	if !s.ready.Load() {
		fmt.Fprintln(os.Stderr, "database initialization did not complete")
		return 1
	}
	defer s.cancel()
	s.requestSource = "CLI"
	if len(args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: export ENTITY [--page-size N --page-token TOKEN --updated-since RFC3339] | import FILE")
		return 2
	}
	switch args[0] {
	case "export":
		flags := flag.NewFlagSet("export", flag.ContinueOnError)
		flags.SetOutput(io.Discard)
		size := flags.String("page-size", "", "")
		token := flags.String("page-token", "", "")
		since := flags.String("updated-since", "", "")
		if e := flags.Parse(args[2:]); e != nil || len(flags.Args()) != 0 {
			fmt.Fprintln(os.Stderr, "invalid export arguments")
			return 2
		}
		q := url.Values{}
		if *size != "" {
			q.Set("page_size", *size)
		}
		if *token != "" {
			q.Set("page_token", *token)
		}
		if *since != "" {
			q.Set("updated_since", *since)
		}
		r, _ := http.NewRequestWithContext(ctx, "GET", "http://localhost/api/v1/export/"+url.PathEscape(args[1])+"?"+q.Encode(), nil)
		w := &bufferedResponse{header: make(http.Header)}
		transactionalRequests(s, http.HandlerFunc(func(out http.ResponseWriter, r *http.Request) {
			s.mu.Lock()
			defer s.mu.Unlock()
			dataExportLocked(out, r, s, "local-operator", args[1])
		})).ServeHTTP(w, r)
		if w.code >= 400 {
			fmt.Fprintln(os.Stderr, "export did not complete")
			return 1
		}
		_, e := os.Stdout.Write(w.body.Bytes())
		if e != nil {
			return 1
		}
		return 0
	case "import":
		if len(args) != 2 {
			fmt.Fprintln(os.Stderr, "invalid import arguments")
			return 2
		}
		body, e := os.ReadFile(args[1])
		if e != nil {
			fmt.Fprintln(os.Stderr, "import input cannot be read")
			return 1
		}
		var operation dataImportOperation
		w := &bufferedResponse{header: make(http.Header)}
		request, _ := http.NewRequestWithContext(ctx, "POST", "http://localhost/api/v1/admin/imports", nil)
		transactionalRequests(s, http.HandlerFunc(func(out http.ResponseWriter, r *http.Request) {
			s.mu.Lock()
			defer s.mu.Unlock()
			actor := "local-operator"
			for email, u := range s.users {
				if s.hasRole(email, "platform_administrator") && u.Active {
					actor = email
					break
				}
			}
			operation, e = submitDATAImportLocked(s, actor, body)
			if e != nil {
				out.WriteHeader(503)
			} else {
				out.WriteHeader(202)
			}
		})).ServeHTTP(w, request)
		if w.code >= 400 {
			e = fmt.Errorf("import transaction unavailable")
		}

		if e != nil {
			fmt.Fprintln(os.Stderr, "import could not be accepted")
			return 1
		}
		operation, e = waitDATAImport(ctx, s, operation.OperationID)
		if e != nil {
			fmt.Fprintln(os.Stderr, "import did not complete successfully")
			return 1
		}
		if e = json.NewEncoder(os.Stdout).Encode(dataOperationProjection(operation)); e != nil {
			return 1
		}
		return 0
	default:
		fmt.Fprintln(os.Stderr, "unknown subcommand")
		return 2
	}
}
