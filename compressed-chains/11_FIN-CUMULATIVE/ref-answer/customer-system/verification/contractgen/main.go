// The public route definition is the actual Go ServeMux registration and handler AST.
package main

import (
	"encoding/json"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
)

func main() {
	files, _ := filepath.Glob("cmd/app/*.go")
	fset := token.NewFileSet()
	functions := map[string]ast.Node{}
	units := []*ast.File{}
	for _, name := range files {
		if strings.HasSuffix(name, "_test.go") {
			continue
		}
		raw, e := os.ReadFile(name)
		if e != nil {
			panic(e)
		}
		f, e := parser.ParseFile(fset, name, raw, 0)
		if e != nil {
			panic(e)
		}
		units = append(units, f)
		for _, d := range f.Decls {
			if fn, ok := d.(*ast.FuncDecl); ok {
				functions[fn.Name.Name] = fn.Body
			}
		}
		ast.Inspect(f, func(n ast.Node) bool {
			if a, ok := n.(*ast.AssignStmt); ok {
				for i, r := range a.Rhs {
					if lit, ok := r.(*ast.FuncLit); ok && i < len(a.Lhs) {
						if id, ok := a.Lhs[i].(*ast.Ident); ok {
							functions[id.Name] = lit.Body
						}
					}
				}
			}
			return true
		})
	}
	method := func(x ast.Expr) string {
		if s, ok := x.(*ast.SelectorExpr); ok {
			if id, ok := s.X.(*ast.Ident); ok && id.Name == "http" && strings.HasPrefix(s.Sel.Name, "Method") {
				return strings.ToUpper(strings.TrimPrefix(s.Sel.Name, "Method"))
			}
		}
		if lit, ok := x.(*ast.BasicLit); ok && lit.Kind == token.STRING {
			v, _ := strconv.Unquote(lit.Value)
			switch v {
			case "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE":
				return v
			}
		}
		return ""
	}
	var methods func(ast.Node, map[string]bool) map[string]bool
	methods = func(body ast.Node, seen map[string]bool) map[string]bool {
		out := map[string]bool{}
		if body == nil {
			return out
		}
		ast.Inspect(body, func(n ast.Node) bool {
			switch t := n.(type) {
			case *ast.BinaryExpr:
				if s, ok := t.X.(*ast.SelectorExpr); ok && s.Sel.Name == "Method" {
					if m := method(t.Y); m != "" {
						out[m] = true
					}
				}
				if s, ok := t.Y.(*ast.SelectorExpr); ok && s.Sel.Name == "Method" {
					if m := method(t.X); m != "" {
						out[m] = true
					}
				}
			case *ast.SwitchStmt:
				if s, ok := t.Tag.(*ast.SelectorExpr); ok && s.Sel.Name == "Method" {
					for _, item := range t.Body.List {
						if c, ok := item.(*ast.CaseClause); ok {
							for _, x := range c.List {
								if m := method(x); m != "" {
									out[m] = true
								}
							}
						}
					}
				}
			case *ast.CallExpr:
				if receiver, ok := t.Fun.(*ast.SelectorExpr); ok {
					name := receiver.Sel.Name
					if !seen[name] && functions[name] != nil {
						seen[name] = true
						for m := range methods(functions[name], seen) {
							out[m] = true
						}
					}
				}
				if id, ok := t.Fun.(*ast.Ident); ok {
					if id.Name == "requireMethod" && len(t.Args) >= 3 {
						if m := method(t.Args[2]); m != "" {
							out[m] = true
						}
					} else if !seen[id.Name] && functions[id.Name] != nil {
						seen[id.Name] = true
						for m := range methods(functions[id.Name], seen) {
							out[m] = true
						}
					}
				}
			}
			return true
		})
		return out
	}
	paths := map[string]map[string]any{}
	families := []string{}
	for _, f := range units {
		stack := []ast.Node{}
		ast.Inspect(f, func(n ast.Node) bool {
			if n == nil {
				stack = stack[:len(stack)-1]
				return true
			}
			stack = append(stack, n)
			call, ok := n.(*ast.CallExpr)
			if !ok || len(call.Args) != 2 {
				return true
			}
			sel, ok := call.Fun.(*ast.SelectorExpr)
			if !ok || sel.Sel.Name != "HandleFunc" {
				return true
			}
			routes := literalStrings(call.Args[0], routeEnvironment(stack, call.Pos()))
			if len(routes) == 0 {
				panic("unresolved route registration expression")
			}
			for _, route := range routes {
				if !(strings.HasPrefix(route, "/api/") || strings.HasPrefix(route, "/auth/") || strings.HasPrefix(route, "/integrations/") || route == "/healthz" || route == "/readyz" || route == "/metrics") || route == "/api/" || route == "/api/v1" || route == "/api/gateway" || route == "/api/automation/" {
					continue
				}
				var body ast.Node
				switch h := call.Args[1].(type) {
				case *ast.FuncLit:
					body = h.Body
				case *ast.Ident:
					body = functions[h.Name]
					if local := localHandler(stack, h.Name, call.Pos()); local != nil {
						body = local
					}
				case *ast.SelectorExpr:
					body = functions[h.Sel.Name]
				}
				if body == nil {
					panic("unresolved active route handler: " + route)
				}
				allowed := methods(body, map[string]bool{})
				unguarded := len(allowed) == 0
				if unguarded {
					for _, method := range []string{"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE"} {
						allowed[method] = true
					}
				}
				path := route
				if strings.HasSuffix(route, "/") {
					path += "{resource_path}"
					families = append(families, path)
				}
				if paths[path] == nil {
					paths[path] = map[string]any{}
				}
				for m := range allowed {
					op := map[string]any{"operationId": strings.ToLower(m) + strings.NewReplacer("/", "_", "{", "", "}", "").Replace(path), "responses": responseDefinitions(body, functions, map[string]bool{}), "x-go-route-pattern": route}
					auth := observedAuthentication(body, functions, map[string]bool{})
					if len(auth) > 0 {
						var names []string
						for name := range auth {
							names = append(names, name)
						}
						sort.Strings(names)
						op["x-observed-authentication"] = names
						// An identity lookup alone may be optional on a public route.
						// Advertise required session authentication only when the
						// reachable handler also explicitly rejects absent identity.
						responses := op["responses"].(map[string]any)
						if auth["sessionCookie"] && responses["401"] != nil {
							op["security"] = []any{map[string]any{"sessionCookie": []string{}}}
						}
					}
					if unguarded {
						op["x-method-guard"] = "none; handler applies to arbitrary HTTP methods"
					}
					if strings.HasSuffix(route, "/") {
						op["parameters"] = []any{map[string]any{"name": "resource_path", "in": "path", "required": true, "schema": map[string]string{"type": "string"}}}
						op["x-route-family"] = true
					}
					paths[path][strings.ToLower(m)] = op
				}
			}
			return true
		})
	}
	sort.Strings(families)
	document := map[string]any{"openapi": "3.0.3", "info": map[string]string{"title": "City311 assembled public API", "version": "2026.11"}, "paths": paths, "components": map[string]any{"securitySchemes": map[string]any{"sessionCookie": map[string]string{"type": "apiKey", "in": "cookie", "name": "city311_session"}, "integrationBearer": map[string]string{"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}, "metricsBasic": map[string]string{"type": "http", "scheme": "basic"}}}, "x-definition": "Actual Go ServeMux registration and reachable handler method guards", "x-dynamic-route-families": families, "x-coverage-limit": "Prefix dispatch families are represented by resource_path; operation-specific nested subpaths and field schemas are not independently expanded or certified."}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	if e := enc.Encode(document); e != nil {
		panic(e)
	}
}

func literalStrings(x ast.Expr, env map[string][]string) []string {
	switch v := x.(type) {
	case *ast.BasicLit:
		if v.Kind == token.STRING {
			value, e := strconv.Unquote(v.Value)
			if e == nil {
				return []string{value}
			}
		}
	case *ast.Ident:
		return env[v.Name]
	case *ast.SelectorExpr:
		if id, ok := v.X.(*ast.Ident); ok {
			return env[id.Name+"."+v.Sel.Name]
		}
	case *ast.BinaryExpr:
		if v.Op == token.ADD {
			out := []string{}
			for _, a := range literalStrings(v.X, env) {
				for _, b := range literalStrings(v.Y, env) {
					out = append(out, a+b)
				}
			}
			return out
		}
	}
	return nil
}
func appendUnique(env map[string][]string, key string, values []string) {
	for _, value := range values {
		found := false
		for _, old := range env[key] {
			found = found || old == value
		}
		if !found {
			env[key] = append(env[key], value)
		}
	}
}
func collectAssignments(n ast.Node, env map[string][]string) {
	ast.Inspect(n, func(child ast.Node) bool {
		if _, ok := child.(*ast.FuncLit); ok {
			return false
		}
		if a, ok := child.(*ast.AssignStmt); ok {
			for i, lhs := range a.Lhs {
				if id, ok := lhs.(*ast.Ident); ok && i < len(a.Rhs) {
					appendUnique(env, id.Name, literalStrings(a.Rhs[i], env))
				}
			}
		}
		return true
	})
}
func routeEnvironment(stack []ast.Node, at token.Pos) map[string][]string {
	env := map[string][]string{}
	for _, n := range stack {
		switch node := n.(type) {
		case *ast.RangeStmt:
			literal, ok := node.X.(*ast.CompositeLit)
			if !ok {
				continue
			}
			value, ok := node.Value.(*ast.Ident)
			if !ok {
				continue
			}
			var fields []string
			if array, ok := literal.Type.(*ast.ArrayType); ok {
				if structure, ok := array.Elt.(*ast.StructType); ok {
					for _, f := range structure.Fields.List {
						for _, name := range f.Names {
							fields = append(fields, name.Name)
						}
					}
				}
			}
			for _, element := range literal.Elts {
				appendUnique(env, value.Name, literalStrings(element, env))
				if row, ok := element.(*ast.CompositeLit); ok {
					for i, item := range row.Elts {
						if pair, ok := item.(*ast.KeyValueExpr); ok {
							if name, ok := pair.Key.(*ast.Ident); ok {
								appendUnique(env, value.Name+"."+name.Name, literalStrings(pair.Value, env))
							}
						} else if i < len(fields) {
							appendUnique(env, value.Name+"."+fields[i], literalStrings(item, env))
						}
					}
				}
			}
		case *ast.BlockStmt:
			for _, statement := range node.List {
				if statement.End() < at {
					collectAssignments(statement, env)
				}
			}
		}
	}
	return env
}

func localHandler(stack []ast.Node, name string, at token.Pos) ast.Node {
	var body ast.Node
	for _, n := range stack {
		if block, ok := n.(*ast.BlockStmt); ok {
			for _, s := range block.List {
				if s.End() >= at {
					continue
				}
				if a, ok := s.(*ast.AssignStmt); ok {
					for i, left := range a.Lhs {
						if id, ok := left.(*ast.Ident); ok && id.Name == name && i < len(a.Rhs) {
							if literal, ok := a.Rhs[i].(*ast.FuncLit); ok {
								body = literal.Body
							}
						}
					}
				}
			}
		}
	}
	return body
}
func responseDefinitions(body ast.Node, functions map[string]ast.Node, seen map[string]bool) map[string]any {
	out := map[string]any{"default": map[string]string{"description": "Public outcome governed by active authentication, validation and domain rules"}}
	known := map[string]string{"StatusOK": "200", "StatusCreated": "201", "StatusAccepted": "202", "StatusNoContent": "204", "StatusBadRequest": "400", "StatusUnauthorized": "401", "StatusForbidden": "403", "StatusNotFound": "404", "StatusMethodNotAllowed": "405", "StatusConflict": "409", "StatusUnprocessableEntity": "422", "StatusTooManyRequests": "429", "StatusInternalServerError": "500", "StatusBadGateway": "502", "StatusServiceUnavailable": "503"}
	ast.Inspect(body, func(n ast.Node) bool {
		call, ok := n.(*ast.CallExpr)
		if !ok {
			return true
		}
		name := ""
		if id, ok := call.Fun.(*ast.Ident); ok {
			name = id.Name
		}
		if selector, ok := call.Fun.(*ast.SelectorExpr); ok {
			name = selector.Sel.Name
		}
		if (name == "jsonResponse" || name == "apiError") && len(call.Args) >= 2 {
			status := ""
			switch v := call.Args[1].(type) {
			case *ast.BasicLit:
				if v.Kind == token.INT {
					status = v.Value
				}
			case *ast.SelectorExpr:
				status = known[v.Sel.Name]
			}
			if status != "" {
				out[status] = map[string]string{"description": "Status emitted by the actual handler or reachable response helper"}
			}
		} else if functions[name] != nil && !seen[name] {
			seen[name] = true
			for code, value := range responseDefinitions(functions[name], functions, seen) {
				if code != "default" {
					out[code] = value
				}
			}
		}
		return true
	})
	return out
}
func observedAuthentication(body ast.Node, functions map[string]ast.Node, seen map[string]bool) map[string]bool {
	out := map[string]bool{}
	ast.Inspect(body, func(n ast.Node) bool {
		call, ok := n.(*ast.CallExpr)
		if !ok {
			return true
		}
		name := ""
		if id, ok := call.Fun.(*ast.Ident); ok {
			name = id.Name
		}
		if selector, ok := call.Fun.(*ast.SelectorExpr); ok {
			name = selector.Sel.Name
		}
		if name == "actorFrom" || name == "authenticatedActor" {
			out["sessionCookie"] = true
		}
		if name == "BasicAuth" {
			out["metricsBasic"] = true
		}
		if name == "newIntegrationBearerVerifier" || name == "verify" {
			out["integrationBearer"] = true
		}
		if functions[name] != nil && !seen[name] {
			seen[name] = true
			for kind := range observedAuthentication(functions[name], functions, seen) {
				out[kind] = true
			}
		}
		return true
	})
	return out
}
