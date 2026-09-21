package app

// The generated API description: Section 16.
//
// The description is generated from the gateway's route table, which is the same table the gateway
// dispatches from, so provision 16.3 holds by construction rather than by upkeep: a route that is
// not registered is not described, and a route that is registered is.
//
// Provision 16.5 requires regenerating from unchanged sources to produce "equivalent" output. What
// is generated here is byte-identical on every call: the description carries no generation instant,
// no build identity and no ordering that depends on map iteration. Byte-identical is stronger than
// equivalent, and it is the only reading of provision 16.5 that can be checked. See REPORT.md
// finding F-13.

import (
	"bytes"
	"encoding/json"
	"net/http"
	"regexp"
	"sort"
	"strconv"
	"strings"
)

var pathParameter = regexp.MustCompile(`\{([a-z_]+)\}`)

// describeAPI renders the description. It takes the route table and nothing else: no clock, no
// environment, no filesystem path. Provision 16.6 therefore has nothing to exclude.
func describeAPI(routes []*Route) map[string]any {
	paths := map[string]any{}
	for _, route := range routes {
		// Provision 16.4: an operation below a root marked as not served is not described. No such
		// route can be registered, so this is a guard rather than a filter.
		if _, served, known := rootFor(route.Path); known && !served {
			continue
		}
		if !strings.HasPrefix(route.Path, "/api/") {
			// /healthz and /metrics are not below any root the table in provision 8.3 names.
			// See REPORT.md finding F-14.
			continue
		}
		openAPIPath := pathParameter.ReplaceAllString(route.Path, "{$1}")
		entry, _ := paths[openAPIPath].(map[string]any)
		if entry == nil {
			entry = map[string]any{}
			paths[openAPIPath] = entry
		}
		entry[strings.ToLower(route.Method)] = describeOperation(route)
	}
	return map[string]any{
		"openapi": "3.0.3",
		"info": map[string]any{
			"title": "City311 data services and API gateway",
			// The version is the boundary version of the annex, not the build identity: provision
			// 2.5 keeps build identity out of a public response and provision 16.6 out of this one.
			"version": "2026.1",
		},
		"paths": paths,
		"components": map[string]any{
			"securitySchemes": map[string]any{
				"session": map[string]any{"type": "apiKey", "in": "cookie", "name": sessionCookie},
				"bearer":  map[string]any{"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
				"basic":   map[string]any{"type": "http", "scheme": "basic"},
				"signature": map[string]any{"type": "apiKey", "in": "header", "name": "X-Sink-Signature",
					"description": "Hex HMAC-SHA256 over the timestamp, a period, and the exact body."},
			},
			"schemas": describeSchemas(),
		},
	}
}

func describeOperation(route *Route) map[string]any {
	operation := map[string]any{
		"summary":     route.Summary,
		"operationId": operationID(route),
		// Provision 16.2: the authentication mode is part of the description.
		"x-authentication-mode": string(route.Auth),
		"x-rate-limited":        route.RateLimited,
		"x-boundary-key":        route.Root,
	}
	if parameters := describeParameters(route); len(parameters) > 0 {
		operation["parameters"] = parameters
	}
	if route.Request != "" {
		operation["requestBody"] = map[string]any{
			"required": true,
			"content": map[string]any{
				"application/json": map[string]any{
					"schema": map[string]any{"$ref": "#/components/schemas/" + route.Request},
				},
			},
		}
	}
	responses := map[string]any{}
	for _, status := range route.Statuses {
		description := statusDescription(status)
		content := map[string]any{"application/json": map[string]any{
			"schema": map[string]any{"$ref": "#/components/schemas/Error"},
		}}
		if status < 400 && route.Response != "" {
			content = map[string]any{"application/json": map[string]any{
				"schema": map[string]any{"$ref": "#/components/schemas/" + route.Response},
			}}
		} else if status < 400 {
			content = nil
		}
		entry := map[string]any{"description": description}
		if content != nil {
			entry["content"] = content
		}
		responses[strconv.Itoa(status)] = entry
	}
	operation["responses"] = responses
	switch route.Auth {
	case authSession:
		operation["security"] = []any{map[string]any{"session": []string{}}}
	case authBearer:
		operation["security"] = []any{map[string]any{"bearer": sortedCopy(route.Scopes)}}
	case authBasic:
		operation["security"] = []any{map[string]any{"basic": []string{}}}
	case authSignature:
		operation["security"] = []any{map[string]any{"signature": []string{}}}
	default:
		operation["security"] = []any{}
	}
	return operation
}

func describeParameters(route *Route) []any {
	parameters := []any{}
	for _, match := range pathParameter.FindAllStringSubmatch(route.Path, -1) {
		parameters = append(parameters, map[string]any{
			"name": match[1], "in": "path", "required": true,
			"schema": map[string]any{"type": "string"},
		})
	}
	if route.Response == "ListResponse" || route.Response == "ExportResponse" {
		// The list members fixed by provisions 6.10 to 6.20 and 13.4.
		parameters = append(parameters,
			map[string]any{"name": "page_size", "in": "query", "required": false,
				"schema": map[string]any{"type": "integer", "minimum": 1, "maximum": 100}},
			map[string]any{"name": "page_token", "in": "query", "required": false,
				"schema":      map[string]any{"type": "string"},
				"description": "Opaque to the caller."},
		)
		if route.Response == "ListResponse" {
			parameters = append(parameters,
				map[string]any{"name": "filter", "in": "query", "required": false,
					"schema":      map[string]any{"type": "array", "items": map[string]any{"type": "string"}},
					"description": "field:operator:value; repeatable."},
				map[string]any{"name": "sort", "in": "query", "required": false,
					"schema":      map[string]any{"type": "string"},
					"description": "At most three comma-separated field names; - prefixes a descending field."},
			)
		} else {
			parameters = append(parameters,
				map[string]any{"name": "updated_since", "in": "query", "required": false,
					"schema": map[string]any{"type": "string", "format": "date-time"}},
			)
		}
	}
	if route.Method == "PATCH" || route.Method == "DELETE" {
		if route.Response == "Record" || route.Response == "AdminRecord" || route.Response == "Status" {
			parameters = append(parameters, map[string]any{
				"name": "If-Match", "in": "header", "required": true,
				"schema":      map[string]any{"type": "string"},
				"description": "The caller's expected version, as a quoted decimal.",
			})
		}
	}
	return parameters
}

func operationID(route *Route) string {
	cleaned := pathParameter.ReplaceAllString(route.Path, "by_$1")
	cleaned = strings.NewReplacer("/", "_", "-", "_", ".", "_").Replace(strings.TrimPrefix(cleaned, "/"))
	return strings.ToLower(route.Method) + "_" + cleaned
}

func statusDescription(status int) string {
	switch status {
	case 200:
		return "The operation succeeded."
	case 201:
		return "The resource was created."
	case 202:
		return "The operation was accepted for later completion."
	case 204:
		return "The preflight was answered."
	case 400:
		return "The page token was not recognised."
	case 401:
		return "The caller is not authenticated, or a signature did not verify."
	case 403:
		return "The caller does not hold the required authority or scope."
	case 404:
		return "The resource was not found."
	case 409:
		return "The expected version is not current."
	case 422:
		return "A supplied value or filter is not valid."
	case 428:
		return "The caller's expected version was not supplied."
	case 429:
		return "The published request rate was exceeded."
	case 503:
		return "A dependency is unavailable."
	default:
		return "See the stable error values."
	}
}

func describeSchemas() map[string]any {
	errorValues := sortedCopy(stableErrors)
	validationCodes := sortedCopy(stableValidationCodes)
	return map[string]any{
		"Error": map[string]any{
			"type":     "object",
			"required": []string{"error", "message", "retryable"},
			"properties": map[string]any{
				"error":     map[string]any{"type": "string", "enum": errorValues},
				"message":   map[string]any{"type": "string"},
				"retryable": map[string]any{"type": "boolean"},
				"errors": map[string]any{"type": "array", "items": map[string]any{
					"type":     "object",
					"required": []string{"field", "code"},
					"properties": map[string]any{
						"field": map[string]any{"type": "string",
							"description": "RFC 6901 JSON Pointer rooted at the request body."},
						"code": map[string]any{"type": "string", "enum": validationCodes},
					},
				}},
			},
		},
		"ListResponse": map[string]any{
			"type":     "object",
			"required": []string{"items", "next_page_token", "total_count", "applied_filters", "sort"},
			"properties": map[string]any{
				"items":           map[string]any{"type": "array", "items": map[string]any{"type": "object"}},
				"next_page_token": map[string]any{"type": []string{"string", "null"}},
				"total_count":     map[string]any{"type": "integer"},
				"applied_filters": map[string]any{"type": "array", "items": map[string]any{"type": "object"}},
				"sort":            map[string]any{"type": "array", "items": map[string]any{"type": "string"}},
			},
		},
		"ExportResponse": map[string]any{
			"type":     "object",
			"required": []string{"items", "next_page_token", "generated_at"},
			"properties": map[string]any{
				"items":           map[string]any{"type": "array", "items": map[string]any{"type": "object"}},
				"next_page_token": map[string]any{"type": []string{"string", "null"}},
				"generated_at":    map[string]any{"type": "string", "format": "date-time"},
			},
		},
		"Record": map[string]any{
			"type":     "object",
			"required": []string{"id", "values", "version", "created_at", "updated_at"},
			"properties": map[string]any{
				"id":         map[string]any{"type": "string"},
				"values":     map[string]any{"type": "object"},
				"version":    map[string]any{"type": "integer", "minimum": 1},
				"created_at": map[string]any{"type": "string", "format": "date-time"},
				"updated_at": map[string]any{"type": "string", "format": "date-time"},
			},
		},
		"RecordValues": map[string]any{"type": "object",
			"description": "The declared field values of one record of the named data model."},
		"Model": map[string]any{
			"type":     "object",
			"required": []string{"name", "fields"},
			"properties": map[string]any{
				"name": map[string]any{"type": "string"},
				"fields": map[string]any{"type": "array", "items": map[string]any{
					"type":     "object",
					"required": []string{"name", "type", "required", "unique"},
					"properties": map[string]any{
						"name": map[string]any{"type": "string"},
						"type": map[string]any{"type": "string",
							"enum": []string{"BOOLEAN", "DATE", "DATETIME", "DECIMAL", "INTEGER", "JSON", "REFERENCE", "TEXT"}},
						"required": map[string]any{"type": "boolean"},
						"unique":   map[string]any{"type": "boolean"},
						"active":   map[string]any{"type": "boolean"},
					},
				}},
			},
		},
		"ModelAlteration": map[string]any{"type": "object",
			"description": "One of add_field, widen_field or deactivate_field."},
		"Operation": map[string]any{
			"type":     "object",
			"required": []string{"operation_id", "kind", "status", "progress", "result", "error", "created_at", "updated_at"},
			"properties": map[string]any{
				"operation_id": map[string]any{"type": "string"},
				"kind":         map[string]any{"type": "string"},
				"status": map[string]any{"type": "string",
					"enum": []string{"CANCELLED", "FAILED", "PENDING", "RUNNING", "SUCCEEDED"}},
				"progress":   map[string]any{"type": "integer", "minimum": 0, "maximum": 100},
				"result":     map[string]any{"nullable": true},
				"error":      map[string]any{"nullable": true},
				"created_at": map[string]any{"type": "string", "format": "date-time"},
				"updated_at": map[string]any{"type": "string", "format": "date-time"},
			},
		},
		"Accepted": map[string]any{
			"type":     "object",
			"required": []string{"operation_id"},
			"properties": map[string]any{
				"operation_id": map[string]any{"type": "string"},
				"kind":         map[string]any{"type": "string"},
				"status":       map[string]any{"type": "string"},
			},
		},
		"ImportDocument": map[string]any{
			"type":                 "object",
			"additionalProperties": false,
			"required":             []string{"model", "records"},
			"properties": map[string]any{
				"model": map[string]any{"type": "string", "enum": []string{"resident_account"}},
				"records": map[string]any{"type": "array", "maxItems": 10000, "items": map[string]any{
					"type": "object", "additionalProperties": false,
					"required": []string{"email", "login_identifier", "display_name", "contact_category"},
					"properties": map[string]any{
						"email":              map[string]any{"type": "string", "format": "email"},
						"login_identifier":   map[string]any{"type": "string"},
						"display_name":       map[string]any{"type": "string"},
						"contact_category":   map[string]any{"type": "string"},
						"preferred_language": map[string]any{"type": "string", "enum": []string{"EN", "ES", "VI"}},
						"email_opt_out":      map[string]any{"type": "boolean"},
					},
				}},
			},
		},
		"SinkMessage": map[string]any{
			"type":     "object",
			"required": []string{"message_id"},
			"properties": map[string]any{
				"message_id":    map[string]any{"type": "string"},
				"export_entity": map[string]any{"type": "string"},
				"generated_at":  map[string]any{"type": "string", "format": "date-time"},
				"row_count":     map[string]any{"type": "integer"},
			},
		},
		"SinkReceipt": map[string]any{
			"type":     "object",
			"required": []string{"message_id"},
			"properties": map[string]any{
				"message_id": map[string]any{"type": "string"},
				"status":     map[string]any{"type": "string"},
			},
		},
		"IntegrationClient": map[string]any{
			"type":     "object",
			"required": []string{"client_id", "granted_scopes", "active"},
			"properties": map[string]any{
				"client_id":    map[string]any{"type": "string"},
				"display_name": map[string]any{"type": "string"},
				"granted_scopes": map[string]any{"type": "array", "items": map[string]any{"type": "string",
					"enum": []string{"crm.export", "service_requests.write", "workflow.execute"}}},
				"active": map[string]any{"type": "boolean"},
			},
		},
		"CSRFToken": map[string]any{
			"type":     "object",
			"required": []string{"csrf_token", "header"},
			"properties": map[string]any{
				"csrf_token": map[string]any{"type": "string"},
				"header":     map[string]any{"type": "string"},
			},
		},
		"Status": map[string]any{"type": "object",
			"properties": map[string]any{"status": map[string]any{"type": "string"}}},
		"Session": map[string]any{"type": "object",
			"description": "The current actor's projection."},
		"AdminRecord": map[string]any{"type": "object",
			"description": "An administered draft-and-published record with its version."},
		"Any": map[string]any{"description": "An operation-specific representation."},
	}
}

// renderDescription serialises the description with every object key sorted, so that two
// generations of the same route table are byte-identical (provision 16.5).
func renderDescription(routes []*Route) ([]byte, error) {
	document := describeAPI(routes)
	buffer := &bytes.Buffer{}
	if err := writeCanonicalJSON(buffer, document, 0); err != nil {
		return nil, err
	}
	buffer.WriteByte('\n')
	return buffer.Bytes(), nil
}

// writeCanonicalJSON writes JSON with object keys in sorted order. encoding/json already sorts a
// map's keys, but it does not sort a struct's, and it is the ordering guarantee rather than the
// current behaviour that provision 16.5 needs, so the ordering is done here explicitly.
func writeCanonicalJSON(buffer *bytes.Buffer, value any, depth int) error {
	indent := strings.Repeat("  ", depth)
	switch typed := value.(type) {
	case map[string]any:
		if len(typed) == 0 {
			buffer.WriteString("{}")
			return nil
		}
		keys := make([]string, 0, len(typed))
		for key := range typed {
			keys = append(keys, key)
		}
		sort.Strings(keys)
		buffer.WriteString("{\n")
		for index, key := range keys {
			buffer.WriteString(indent + "  ")
			encoded, err := json.Marshal(key)
			if err != nil {
				return err
			}
			buffer.Write(encoded)
			buffer.WriteString(": ")
			if err := writeCanonicalJSON(buffer, typed[key], depth+1); err != nil {
				return err
			}
			if index < len(keys)-1 {
				buffer.WriteByte(',')
			}
			buffer.WriteByte('\n')
		}
		buffer.WriteString(indent + "}")
		return nil
	case []any:
		if len(typed) == 0 {
			buffer.WriteString("[]")
			return nil
		}
		buffer.WriteString("[\n")
		for index, item := range typed {
			buffer.WriteString(indent + "  ")
			if err := writeCanonicalJSON(buffer, item, depth+1); err != nil {
				return err
			}
			if index < len(typed)-1 {
				buffer.WriteByte(',')
			}
			buffer.WriteByte('\n')
		}
		buffer.WriteString(indent + "]")
		return nil
	case []string:
		converted := make([]any, len(typed))
		for index, item := range typed {
			converted[index] = item
		}
		return writeCanonicalJSON(buffer, converted, depth)
	default:
		encoded, err := json.Marshal(value)
		if err != nil {
			return err
		}
		buffer.Write(encoded)
		return nil
	}
}

// apiDescription serves provision 16.1.
func (server *service) apiDescription(writer http.ResponseWriter, request *http.Request) {
	payload, err := renderDescription(server.gateway.Routes())
	if err != nil {
		writeUnavailable(writer)
		return
	}
	writer.Header().Set("Content-Type", "application/json; charset=utf-8")
	writer.WriteHeader(http.StatusOK)
	_, _ = writer.Write(payload)
}
