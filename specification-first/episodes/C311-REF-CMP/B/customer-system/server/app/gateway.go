package app

// The API gateway: Sections 8 and 9.
//
// Provision 8.1 requires every HTTP operation to be registered on one request path through the
// application. Every route in the delivery is declared here through register(), and every request
// is dispatched by Dispatch(), which applies the pipeline of provision 8.2 once for all of them.

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"sort"
	"strings"
	"sync"
	"time"
)

// AuthMode is how a route establishes its caller. It is reported in the route listing
// (provision 9.10) and in the generated description (provision 16.2).
type AuthMode string

const (
	authPublic    AuthMode = "public"
	authSession   AuthMode = "session"
	authBearer    AuthMode = "bearer"
	authSignature AuthMode = "signature"
	authBasic     AuthMode = "basic"
)

// Route is one registered operation together with everything the gateway, the route listing and
// the generated description need to know about it. Declaring these facts once is what lets
// provision 16.3 hold: the description is generated from the same table the gateway dispatches from.
type Route struct {
	Method        string
	Path          string
	Root          string
	Auth          AuthMode
	Roles         []string
	Scopes        []string
	RateLimited   bool
	StateChanging bool
	Summary       string
	Request       string
	Response      string
	Statuses      []int
	Handler       http.HandlerFunc
}

// boundaryRoot is one row of the table in provision 8.3.
type boundaryRoot struct {
	Key    string
	Root   string
	Served bool
}

// servedRoots is the table of provision 8.3, in the order the work order gives it.
var servedRoots = []boundaryRoot{
	{Key: "city311", Root: "/api/v1", Served: true},
	{Key: "gateway", Root: "/api/gateway", Served: true},
	{Key: "documentation", Root: "/api/docs", Served: true},
	{Key: "system", Root: "/api/system", Served: false},
	{Key: "compose", Root: "/api/compose", Served: false},
	{Key: "automation", Root: "/api/automation", Served: false},
	{Key: "federation", Root: "/api/federation", Served: false},
	{Key: "discovery", Root: "/api/discovery", Served: false},
}

func servedBoundaryKeys() []string {
	keys := []string{}
	for _, root := range servedRoots {
		if root.Served {
			keys = append(keys, root.Key)
		}
	}
	return keys
}

// rootFor returns the boundary key whose root the path falls under, and whether it is served.
func rootFor(path string) (string, bool, bool) {
	best := boundaryRoot{}
	for _, root := range servedRoots {
		if path == root.Root || strings.HasPrefix(path, root.Root+"/") {
			if len(root.Root) > len(best.Root) {
				best = root
			}
		}
	}
	if best.Key == "" {
		return "", false, false
	}
	return best.Key, best.Served, true
}

// stableErrors is the list fixed by provision 8.6.
var stableErrors = []string{
	"UNAUTHENTICATED", "FORBIDDEN", "NOT_FOUND", "VALIDATION_ERROR", "INVALID_STATUS_TRANSITION",
	"IDEMPOTENCY_CONFLICT", "VERSION_CONFLICT", "EXPECTED_VERSION_REQUIRED", "INVALID_FILTER",
	"INVALID_PAGE_TOKEN", "RATE_LIMITED", "INSUFFICIENT_SCOPE", "INVALID_CLIENT", "INVALID_TOKEN",
	"INVALID_SIGNATURE", "INVALID_RESET_TOKEN", "EXPIRED_RESET_TOKEN", "TEMPORARILY_UNAVAILABLE", "OPERATION_FAILED",
}

// stableValidationCodes is the list fixed by provision 8.7.
var stableValidationCodes = []string{
	"REQUIRED", "INVALID_FORMAT", "TOO_SHORT", "TOO_LONG", "OUT_OF_RANGE", "INVALID_VALUE",
	"INACTIVE_VALUE", "TOO_MANY_ITEMS", "DUPLICATE", "CONFLICT",
}

// internalErrorValue is the value a 500 carries. Provision 8.5 requires an `error` member on any
// response of 400 or greater below a served root; provision 8.13 forbids a 500 from carrying a
// value from provision 8.6; provision 8.8 forbids any value outside provision 8.6. The three
// cannot all hold, so provision 8.8 is read as governing the 4xx family that provision 8.6 lists.
// See REPORT.md finding F-03.
const internalErrorValue = "INTERNAL_ERROR"

// Principal is the caller the gateway established, whichever mode established it.
type Principal struct {
	Account *Account
	Session string
	Client  *IntegrationClient
	Scopes  []string
	Mode    AuthMode
}

func (principal *Principal) hasScope(scope string) bool {
	if principal == nil {
		return false
	}
	for _, held := range principal.Scopes {
		if held == scope {
			return true
		}
	}
	return false
}

type principalContextKey struct{}
type routeContextKey struct{}

func principalFrom(request *http.Request) *Principal {
	value, _ := request.Context().Value(principalContextKey{}).(*Principal)
	return value
}

func routeFrom(request *http.Request) *Route {
	value, _ := request.Context().Value(routeContextKey{}).(*Route)
	return value
}

// Gateway is the one request path of provision 8.1.
type Gateway struct {
	mu     sync.RWMutex
	routes []*Route
	mux    *http.ServeMux
	server *service
}

func newGateway(server *service) *Gateway {
	return &Gateway{mux: http.NewServeMux(), server: server}
}

// register adds one operation to the one request path. Registering is the only way a route reaches
// the gateway, so the route listing of provision 9.10 and the description of provision 16.1 cannot
// fall out of step with what is served.
func (gateway *Gateway) register(route Route) {
	if route.Root == "" {
		if key, _, ok := rootFor(route.Path); ok {
			route.Root = key
		}
	}
	if route.Auth == "" {
		route.Auth = authPublic
	}
	stored := route
	gateway.mu.Lock()
	gateway.routes = append(gateway.routes, &stored)
	gateway.mu.Unlock()
	pattern := route.Method + " " + route.Path
	gateway.mux.HandleFunc(pattern, func(writer http.ResponseWriter, request *http.Request) {
		gateway.serveRoute(&stored, writer, request)
	})
}

func (gateway *Gateway) Routes() []*Route {
	gateway.mu.RLock()
	defer gateway.mu.RUnlock()
	routes := append([]*Route(nil), gateway.routes...)
	sort.Slice(routes, func(i, j int) bool {
		if routes[i].Path != routes[j].Path {
			return routes[i].Path < routes[j].Path
		}
		return routes[i].Method < routes[j].Method
	})
	return routes
}

// Dispatch is the head of the one request path. The stages run in the order provision 8.2 fixes:
// request correlation, authentication, authorisation, and the typed-error boundary.
//
// The boundary is the outermost stage rather than the innermost, because a boundary registered
// after authorisation could not shape the answer authorisation itself produced. See REPORT.md
// finding F-05 and decision log D-15.
func (gateway *Gateway) Dispatch(writer http.ResponseWriter, request *http.Request) {
	// Stage 1: request correlation.
	requestID := request.Header.Get("X-Request-Id")
	if !safeRequestID.MatchString(requestID) {
		requestID = fmt.Sprintf("city311-%06d", gateway.server.ids.Add(1))
	}
	writer.Header().Set("X-Request-Id", requestID)
	request = request.WithContext(context.WithValue(request.Context(), requestIDContextKey{}, requestID))

	recorded := &statusWriter{ResponseWriter: writer}
	boundary := &errorBoundary{ResponseWriter: recorded, path: request.URL.Path}

	defer func() {
		if recovered := recover(); recovered != nil {
			// Provision 8.13: a 500 does not carry a stable error value. Provision 2.7: no stack
			// trace, no path, no credential leaves the process.
			gateway.server.logger.Event("error", "gateway", "handler_panicked", map[string]any{
				"request_id": requestID,
				"route":      metricPath(request.Pattern),
			})
			if !recorded.wrote {
				writeJSON(recorded, http.StatusInternalServerError, map[string]any{
					"error":     internalErrorValue,
					"message":   "The request could not be completed.",
					"retryable": true,
				})
			}
		}
		status := recorded.status
		if status == 0 {
			status = http.StatusOK
		}
		path := metricPath(request.Pattern)
		gateway.server.metrics.Observe(status, request.Method, path)
		if boundary.breach != "" {
			// A handler returned something provisions 8.5 to 8.13 do not allow. The route and the
			// reason are logged; neither is a credential, a body or a query string (provision 2.8).
			gateway.server.logger.Event("error", "gateway", "error_contract_breached", map[string]any{
				"request_id": requestID, "path": path, "status": status, "reason": boundary.breach,
			})
		}
		gateway.server.logger.Event("info", "http", "request_completed", map[string]any{
			"request_id": requestID,
			"method":     request.Method,
			"path":       path,
			"status":     status,
		})
	}()

	// A root the table in provision 8.3 marks as not served answers 404 before anything else looks
	// at the request (provision 8.4).
	if key, served, known := rootFor(request.URL.Path); known && !served {
		gateway.server.logger.Event("info", "gateway", "unserved_root", map[string]any{
			"request_id": requestID, "boundary_key": key,
		})
		writeJSON(boundary, http.StatusNotFound, map[string]any{
			"error": "NOT_FOUND", "message": "The requested API resource was not found.", "retryable": false,
		})
		return
	}

	// Provision 9.3: a cross-origin preflight for a served root is answered here, before routing,
	// because a preflight carries no credentials and matches no operation.
	if request.Method == http.MethodOptions {
		if _, _, known := rootFor(request.URL.Path); known {
			gateway.server.writePreflight(boundary, request)
			return
		}
	}
	gateway.server.applyCORS(boundary, request)

	gateway.mux.ServeHTTP(boundary, request)
}

// serveRoute runs the per-operation part of the pipeline: authentication, then the protections of
// Section 9, then authorisation, then the operation's own handler. Provision 9.12: every stage here
// runs before the handler does.
func (gateway *Gateway) serveRoute(route *Route, writer http.ResponseWriter, request *http.Request) {
	server := gateway.server
	request = request.WithContext(context.WithValue(request.Context(), routeContextKey{}, route))

	// Stage 2: authentication.
	principal, failure := server.authenticate(request, route)
	if failure != nil {
		failure.write(writer)
		return
	}
	request = request.WithContext(context.WithValue(request.Context(), principalContextKey{}, principal))

	// Provisions 9.1 and 9.2: a state-changing browser operation needs a valid token.
	if failure := server.checkCSRF(request, route, principal); failure != nil {
		failure.write(writer)
		return
	}

	// Provisions 9.6 to 9.9: the published rate is enforced for each integration client.
	if failure := server.checkRate(writer, route, principal); failure != nil {
		failure.write(writer)
		return
	}

	// Stage 3: authorisation.
	if failure := server.authorise(route, principal); failure != nil {
		failure.write(writer)
		return
	}

	route.Handler(writer, request)
}

// errorBoundary is the typed-error boundary of provisions 8.5 to 8.13. Every response of 400 or
// greater below a served root passes through it, and it is the single place that checks the shape
// the work order fixes. A response that breaks the contract is replaced rather than sent, and the
// breach is logged, so a mistake in one handler cannot put a non-stable error value on the wire.
type errorBoundary struct {
	http.ResponseWriter
	path    string
	status  int
	skipped bool
	// breach names the contract the handler broke, where the boundary had to replace a response.
	breach string
}

func (boundary *errorBoundary) WriteHeader(status int) {
	boundary.status = status
	boundary.ResponseWriter.WriteHeader(status)
}

func (boundary *errorBoundary) Write(data []byte) (int, error) {
	if boundary.status == 0 {
		boundary.status = http.StatusOK
	}
	if boundary.status < 400 || boundary.skipped {
		return boundary.ResponseWriter.Write(data)
	}
	if _, _, known := rootFor(boundary.path); !known {
		return boundary.ResponseWriter.Write(data)
	}
	boundary.skipped = true
	// The status line has already gone out by the time Write is reached, so the marker header cannot
	// be added here. The breach is logged instead; the replacement still happens.
	checked := boundary.check(data)
	return boundary.ResponseWriter.Write(checked)
}

// check verifies the error shape and returns what should go on the wire.
func (boundary *errorBoundary) check(data []byte) []byte {
	body := map[string]any{}
	if err := json.Unmarshal(data, &body); err != nil {
		return boundary.replace("the response was not JSON")
	}
	value, _ := body["error"].(string)
	if value == "" {
		return boundary.replace("the response carried no error value")
	}
	if _, ok := body["message"].(string); !ok {
		return boundary.replace("the response carried no message")
	}
	if _, ok := body["retryable"].(bool); !ok {
		return boundary.replace("the response carried no retryable value")
	}
	serverSide := boundary.status == 500 || boundary.status == 502 || boundary.status == 504
	stable := containsString(stableErrors, value)
	if serverSide && stable {
		// Provision 8.13.
		return boundary.replace("a server-side status carried a stable error value")
	}
	if !serverSide && !stable {
		// Provision 8.8.
		return boundary.replace("the error value is outside provision 8.6")
	}
	if entries, ok := body["errors"].([]any); ok {
		for _, entry := range entries {
			item, ok := entry.(map[string]any)
			if !ok {
				return boundary.replace("a validation entry was not an object")
			}
			code, _ := item["code"].(string)
			field, hasField := item["field"].(string)
			if !hasField || !containsString(stableValidationCodes, code) {
				// Provisions 8.7 and 8.9.
				return boundary.replace("a validation entry is outside provisions 8.7 and 8.9")
			}
			if field != "" && !strings.HasPrefix(field, "/") {
				// Provision 8.10: an RFC 6901 JSON Pointer rooted at the request body.
				return boundary.replace("a validation field was not a JSON Pointer")
			}
		}
	}
	return data
}

func (boundary *errorBoundary) replace(reason string) []byte {
	replacement, _ := json.Marshal(map[string]any{
		"error":     internalErrorValue,
		"message":   "The request could not be completed.",
		"retryable": true,
	})
	boundary.breach = reason
	return replacement
}

func containsString(values []string, value string) bool {
	for _, candidate := range values {
		if candidate == value {
			return true
		}
	}
	return false
}

// httpFailure is a typed answer from a pipeline stage.
type httpFailure struct {
	Status  int
	Value   string
	Message string
	Extra   map[string]any
	Headers map[string]string
}

func (failure *httpFailure) write(writer http.ResponseWriter) {
	for name, value := range failure.Headers {
		writer.Header().Set(name, value)
	}
	body := map[string]any{
		"error":     failure.Value,
		"message":   failure.Message,
		"retryable": failure.Status == http.StatusTooManyRequests || failure.Status == http.StatusServiceUnavailable,
	}
	for name, value := range failure.Extra {
		body[name] = value
	}
	writeJSON(writer, failure.Status, body)
}

var (
	failureUnauthenticated = func() *httpFailure {
		return &httpFailure{Status: http.StatusUnauthorized, Value: "UNAUTHENTICATED", Message: "The operation requires a valid session or token."}
	}
	failureForbidden = func() *httpFailure {
		return &httpFailure{Status: http.StatusForbidden, Value: "FORBIDDEN", Message: "The operation is not permitted."}
	}
)

func nowRFC3339() string { return time.Now().UTC().Format(time.RFC3339) }
