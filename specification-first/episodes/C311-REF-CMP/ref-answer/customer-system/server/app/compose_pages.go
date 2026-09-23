package app

// Pages and navigation (CMP Section 11), charts (Section 12), namespace export and import
// (18.3-18.10), custom fields (Section 15) and contact categories (Section 16).

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"reflect"
	"slices"
	"sort"
	"strings"
	"time"
)

// ---------------------------------------------------------------------------
// Pages.

type pageInput struct {
	Handle    *string           `json:"handle"`
	Title     *string           `json:"title"`
	Labels    map[string]string `json:"labels"`
	ModuleID  *string           `json:"module_id"`
	Visible   *bool             `json:"visible"`
	Blocks    *[]PageBlock      `json:"blocks"`
	NavPos    json.RawMessage   `json:"navigation_position"`
	NavParent *string           `json:"navigation_parent_id"`
}

func (server *service) pageJSON(page *ComposePage, language string) map[string]any {
	blocks := page.Definition.Blocks
	if blocks == nil {
		blocks = []PageBlock{}
	}
	var module any
	if page.Definition.ModuleID != "" {
		module = page.Definition.ModuleID
	}
	return map[string]any{"page_id": page.PageID, "namespace_id": page.NamespaceID, "handle": page.Handle,
		"title": composeLabel(page.Definition.Labels, language, page.Definition.Title), "labels": page.Definition.Labels,
		"module_id": module, "visible": page.Definition.Visible, "blocks": blocks,
		"navigation_position": page.Definition.NavPos, "navigation_parent_id": page.Definition.NavParent,
		"version": page.Version, "created_at": rfc(page.CreatedAt), "updated_at": rfc(page.UpdatedAt)}
}

func (server *service) validatePage(ctx context.Context, namespaceID string, definition *PageDefinition) []fieldError {
	failures := []fieldError{}
	if strings.TrimSpace(definition.Title) == "" {
		failures = append(failures, fieldError{Field: "/title", Code: "REQUIRED"})
	}
	if definition.ModuleID != "" {
		if _, err := server.compose.Module(ctx, server.compose.db, namespaceID, definition.ModuleID); err != nil {
			failures = append(failures, fieldError{Field: "/module_id", Code: "INVALID_VALUE"})
		}
	}
	for index, block := range definition.Blocks {
		pointer := fmt.Sprintf("/blocks/%d", index)
		if !slices.Contains(blockKinds, block.Kind) {
			failures = append(failures, fieldError{Field: pointer + "/kind", Code: "INVALID_VALUE"}) // CMP 11.5
		}
		if strings.TrimSpace(block.Title) == "" {
			failures = append(failures, fieldError{Field: pointer + "/title", Code: "REQUIRED"})
		}
		if block.Kind == "RECORD_LIST" || block.Kind == "RECORD_DETAIL" {
			if block.ModuleID == "" {
				failures = append(failures, fieldError{Field: pointer + "/module_id", Code: "REQUIRED"}) // CMP 11.6
			} else if _, err := server.compose.Module(ctx, server.compose.db, namespaceID, block.ModuleID); err != nil {
				failures = append(failures, fieldError{Field: pointer + "/module_id", Code: "INVALID_VALUE"})
			}
		}
		if block.Kind == "CHART" {
			chartID, _ := block.Config["chart_id"].(string)
			if _, err := server.compose.Chart(ctx, namespaceID, chartID); err != nil {
				failures = append(failures, fieldError{Field: pointer + "/config/chart_id", Code: "INVALID_VALUE"})
			}
		}
	}
	if definition.NavPos != nil && *definition.NavPos < 1 {
		failures = append(failures, fieldError{Field: "/navigation_position", Code: "OUT_OF_RANGE"})
	}
	return failures
}

func applyPageInput(definition *PageDefinition, input pageInput) bool {
	if input.Title != nil {
		definition.Title = *input.Title
	}
	if input.Labels != nil {
		definition.Labels = input.Labels
	}
	if input.ModuleID != nil {
		definition.ModuleID = *input.ModuleID
	}
	if input.Visible != nil {
		definition.Visible = *input.Visible
	}
	if input.Blocks != nil {
		definition.Blocks = *input.Blocks
	}
	if input.NavParent != nil {
		definition.NavParent = *input.NavParent
	}
	if len(input.NavPos) > 0 {
		if string(input.NavPos) == "null" {
			definition.NavPos = nil
		} else {
			var position int
			if json.Unmarshal(input.NavPos, &position) != nil {
				return false
			}
			definition.NavPos = &position
		}
	}
	for index := range definition.Blocks {
		if definition.Blocks[index].Config == nil {
			definition.Blocks[index].Config = map[string]any{}
		}
	}
	return true
}

func (server *service) cmpPageList(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	pages, err := server.compose.Pages(request.Context(), namespace.NamespaceID)
	if err != nil {
		server.composeUnavailable(writer, "page_list_failed", err)
		return
	}
	language := selectLanguage(request)
	items := []map[string]any{}
	for _, page := range pages {
		items = append(items, server.pageJSON(page, language))
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

func (server *service) cmpPageCreate(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	var input pageInput
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	definition := PageDefinition{Visible: true, Blocks: []PageBlock{}}
	if !applyPageInput(&definition, input) {
		writeValidationError(writer, fieldError{Field: "/navigation_position", Code: "INVALID_FORMAT"})
		return
	}
	failures := server.validatePage(request.Context(), namespace.NamespaceID, &definition)
	if input.Handle == nil || !handlePattern.MatchString(*input.Handle) {
		failures = append([]fieldError{{Field: "/handle", Code: "INVALID_FORMAT"}}, failures...)
	}
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	payload, _ := json.Marshal(definition)
	id, now := randomToken("pg_"), time.Now().UTC()
	if _, err := server.compose.db.ExecContext(request.Context(), `INSERT INTO compose_page (page_id, namespace_id, handle, definition, version, created_at, updated_at)
		VALUES ($1,$2,$3,$4,1,$5,$5)`, id, namespace.NamespaceID, *input.Handle, payload, now); err != nil {
		if isUniqueViolation(err) {
			writeValidationError(writer, fieldError{Field: "/handle", Code: "DUPLICATE"})
			return
		}
		server.composeUnavailable(writer, "page_create_failed", err)
		return
	}
	server.composeAudit(request, "compose_page", id, "page.created", nil, map[string]any{"handle": *input.Handle})
	page, _ := server.compose.Page(request.Context(), namespace.NamespaceID, id)
	writeJSON(writer, http.StatusCreated, server.pageJSON(page, selectLanguage(request)))
}

// pageOpenable is CMP 11.10-11.12: a caller may open a page only where it may read every module the
// page presents, through the page itself or one of its blocks.
func (server *service) pageOpenable(ctx context.Context, page *ComposePage, account *Account) bool {
	if !page.Definition.Visible && !hasRole(account, "platform_administrator") {
		return false
	}
	modules := []string{}
	if page.Definition.ModuleID != "" {
		modules = append(modules, page.Definition.ModuleID)
	}
	for _, block := range page.Definition.Blocks {
		if block.ModuleID != "" {
			modules = append(modules, block.ModuleID)
		}
	}
	for _, id := range modules {
		module, err := server.compose.ModuleByID(ctx, id)
		if err != nil || !mayAtAll(module, account, actRead) {
			return false
		}
	}
	return isStaffAccount(account)
}

func (server *service) cmpPageRead(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	page, err := server.compose.Page(request.Context(), namespace.NamespaceID, request.PathValue("page_id"))
	if err != nil {
		server.notFound(writer, "The page was not found.")
		return
	}
	if !server.pageOpenable(request.Context(), page, callerAccount(request)) {
		failureForbidden().write(writer) // CMP 11.12
		return
	}
	writeJSON(writer, http.StatusOK, server.pageJSON(page, selectLanguage(request)))
}

func (server *service) cmpPagePatch(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	page, err := server.compose.Page(request.Context(), namespace.NamespaceID, request.PathValue("page_id"))
	if err != nil {
		server.notFound(writer, "The page was not found.")
		return
	}
	version, ok := requireIfMatch(writer, request) // CMP 11.13
	if !ok {
		return
	}
	var input pageInput
	if decodeBody(request, 1<<20, &input) != nil || input.Handle != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if version != page.Version {
		writeVersionConflict(writer, page.Version)
		return
	}
	definition := page.Definition
	if !applyPageInput(&definition, input) {
		writeValidationError(writer, fieldError{Field: "/navigation_position", Code: "INVALID_FORMAT"})
		return
	}
	if failures := server.validatePage(request.Context(), namespace.NamespaceID, &definition); len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	payload, _ := json.Marshal(definition)
	result, err := server.compose.db.ExecContext(request.Context(), `UPDATE compose_page SET definition=$2, version=version+1, updated_at=now() WHERE page_id=$1 AND version=$3`, page.PageID, payload, version)
	if err != nil {
		server.composeUnavailable(writer, "page_update_failed", err)
		return
	}
	if affected, _ := result.RowsAffected(); affected == 0 {
		current, _ := server.compose.Page(request.Context(), namespace.NamespaceID, page.PageID)
		writeVersionConflict(writer, current.Version)
		return
	}
	server.composeAudit(request, "compose_page", page.PageID, "page.updated", nil, map[string]any{"handle": page.Handle})
	updated, _ := server.compose.Page(request.Context(), namespace.NamespaceID, page.PageID)
	writeJSON(writer, http.StatusOK, server.pageJSON(updated, selectLanguage(request)))
}

func (server *service) cmpPageDelete(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	page, err := server.compose.Page(request.Context(), namespace.NamespaceID, request.PathValue("page_id"))
	if err != nil {
		server.notFound(writer, "The page was not found.")
		return
	}
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	if version != page.Version {
		writeVersionConflict(writer, page.Version)
		return
	}
	if _, err := server.compose.db.ExecContext(request.Context(), `DELETE FROM compose_page WHERE page_id = $1`, page.PageID); err != nil {
		server.composeUnavailable(writer, "page_delete_failed", err)
		return
	}
	server.composeAudit(request, "compose_page", page.PageID, "page.deleted", map[string]any{"handle": page.Handle}, nil)
	writeJSON(writer, http.StatusOK, map[string]any{"status": "deleted"}) // CMP 11.14: navigation reads pages live.
}

// cmpNavigation returns the navigation tree (CMP 11.7, 11.9-11.11). A page without a position is
// not in navigation. A child whose parent is not openable is not shown either.
func (server *service) cmpNavigation(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	pages, err := server.compose.Pages(request.Context(), namespace.NamespaceID)
	if err != nil {
		server.composeUnavailable(writer, "navigation_failed", err)
		return
	}
	account := callerAccount(request)
	language := selectLanguage(request)
	open := map[string]*ComposePage{}
	for _, page := range pages {
		if page.Definition.NavPos != nil && page.Definition.Visible && server.pageOpenable(request.Context(), page, account) {
			open[page.PageID] = page
		}
	}
	var build func(parent string) []map[string]any
	build = func(parent string) []map[string]any {
		level := []*ComposePage{}
		for _, page := range open {
			if page.Definition.NavParent == parent {
				level = append(level, page)
			}
		}
		sort.Slice(level, func(i, j int) bool {
			if *level[i].Definition.NavPos != *level[j].Definition.NavPos {
				return *level[i].Definition.NavPos < *level[j].Definition.NavPos
			}
			return level[i].Handle < level[j].Handle
		})
		out := []map[string]any{}
		for _, page := range level {
			out = append(out, map[string]any{"page_id": page.PageID, "handle": page.Handle,
				"title":    composeLabel(page.Definition.Labels, language, page.Definition.Title),
				"position": *page.Definition.NavPos, "children": build(page.PageID)})
		}
		return out
	}
	writeJSON(writer, http.StatusOK, map[string]any{"namespace_id": namespace.NamespaceID, "items": build("")})
}

// ---------------------------------------------------------------------------
// Charts.

type chartInput struct {
	Handle      *string           `json:"handle"`
	Name        *string           `json:"name"`
	Labels      map[string]string `json:"labels"`
	ModuleID    *string           `json:"module_id"`
	Dimension   *string           `json:"dimension"`
	Metric      *string           `json:"metric"`
	Aggregation *string           `json:"aggregation"`
}

func (server *service) chartJSON(chart *ComposeChart, language string) map[string]any {
	return map[string]any{"chart_id": chart.ChartID, "namespace_id": chart.NamespaceID, "handle": chart.Handle,
		"name": composeLabel(chart.Definition.Labels, language, chart.Definition.Name), "labels": chart.Definition.Labels,
		"module_id": chart.Definition.ModuleID, "version": chart.Version,
		"report_definition": map[string]any{"dimension": chart.Definition.Dimension, "metric": chart.Definition.Metric, "aggregation": chart.Definition.Aggregation},
		"created_at":        rfc(chart.CreatedAt), "updated_at": rfc(chart.UpdatedAt)}
}

// validateChart applies CMP 12.3-12.6 and 12.11 against the module's current fields.
func (server *service) validateChart(ctx context.Context, namespaceID string, definition ChartDefinition) []fieldError {
	failures := []fieldError{}
	module, err := server.compose.Module(ctx, server.compose.db, namespaceID, definition.ModuleID)
	if err != nil {
		return append(failures, fieldError{Field: "/module_id", Code: "INVALID_VALUE"})
	}
	fields, _ := server.compose.EffectiveFields(ctx, module)
	find := func(handle string) *ComposeField {
		for index := range fields {
			if fields[index].Handle == handle {
				return &fields[index]
			}
		}
		return nil
	}
	if definition.Dimension != "created_at" {
		if field := find(definition.Dimension); field == nil || !field.Active || field.Type == "FILE" {
			failures = append(failures, fieldError{Field: "/dimension", Code: "INVALID_VALUE"})
		}
	}
	if !slices.Contains(aggregations, definition.Aggregation) {
		failures = append(failures, fieldError{Field: "/aggregation", Code: "INVALID_VALUE"})
	}
	if definition.Metric == "count" {
		if definition.Aggregation != "COUNT" && definition.Aggregation != "" {
			failures = append(failures, fieldError{Field: "/aggregation", Code: "INVALID_VALUE"})
		}
	} else if field := find(definition.Metric); field == nil || !field.Active || (field.Type != "INTEGER" && field.Type != "DECIMAL") {
		failures = append(failures, fieldError{Field: "/metric", Code: "INVALID_VALUE"})
	}
	return failures
}

func (server *service) cmpChartList(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	charts, err := server.compose.Charts(request.Context(), namespace.NamespaceID)
	if err != nil {
		server.composeUnavailable(writer, "chart_list_failed", err)
		return
	}
	language := selectLanguage(request)
	items := []map[string]any{}
	for _, chart := range charts {
		items = append(items, server.chartJSON(chart, language))
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

func applyChartInput(definition *ChartDefinition, input chartInput) {
	if input.Name != nil {
		definition.Name = *input.Name
	}
	if input.Labels != nil {
		definition.Labels = input.Labels
	}
	if input.ModuleID != nil {
		definition.ModuleID = *input.ModuleID
	}
	if input.Dimension != nil {
		definition.Dimension = *input.Dimension
	}
	if input.Metric != nil {
		definition.Metric = *input.Metric
	}
	if input.Aggregation != nil {
		definition.Aggregation = *input.Aggregation
	}
}

func (server *service) cmpChartCreate(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	var input chartInput
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	definition := ChartDefinition{}
	applyChartInput(&definition, input)
	failures := []fieldError{}
	if input.Handle == nil || !handlePattern.MatchString(*input.Handle) {
		failures = append(failures, fieldError{Field: "/handle", Code: "INVALID_FORMAT"})
	}
	if strings.TrimSpace(definition.Name) == "" {
		failures = append(failures, fieldError{Field: "/name", Code: "REQUIRED"})
	}
	failures = append(failures, server.validateChart(request.Context(), namespace.NamespaceID, definition)...)
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	payload, _ := json.Marshal(definition)
	id, now := randomToken("ch_"), time.Now().UTC()
	if _, err := server.compose.db.ExecContext(request.Context(), `INSERT INTO compose_chart (chart_id, namespace_id, handle, definition, version, created_at, updated_at)
		VALUES ($1,$2,$3,$4,1,$5,$5)`, id, namespace.NamespaceID, *input.Handle, payload, now); err != nil {
		if isUniqueViolation(err) {
			writeValidationError(writer, fieldError{Field: "/handle", Code: "DUPLICATE"})
			return
		}
		server.composeUnavailable(writer, "chart_create_failed", err)
		return
	}
	server.composeAudit(request, "compose_chart", id, "chart.created", nil, map[string]any{"handle": *input.Handle})
	chart, _ := server.compose.Chart(request.Context(), namespace.NamespaceID, id)
	writeJSON(writer, http.StatusCreated, server.chartJSON(chart, selectLanguage(request)))
}

func (server *service) chartFor(writer http.ResponseWriter, request *http.Request) (*ComposeNamespace, *ComposeChart, bool) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return nil, nil, false
	}
	chart, err := server.compose.Chart(request.Context(), namespace.NamespaceID, request.PathValue("chart_id"))
	if err != nil {
		server.notFound(writer, "The chart was not found.")
		return nil, nil, false
	}
	return namespace, chart, true
}

func (server *service) cmpChartRead(writer http.ResponseWriter, request *http.Request) {
	if _, chart, ok := server.chartFor(writer, request); ok {
		writeJSON(writer, http.StatusOK, server.chartJSON(chart, selectLanguage(request)))
	}
}

func (server *service) cmpChartPatch(writer http.ResponseWriter, request *http.Request) {
	namespace, chart, ok := server.chartFor(writer, request)
	if !ok {
		return
	}
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	var input chartInput
	if decodeBody(request, 1<<20, &input) != nil || input.Handle != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if version != chart.Version {
		writeVersionConflict(writer, chart.Version)
		return
	}
	definition := chart.Definition
	applyChartInput(&definition, input)
	if failures := server.validateChart(request.Context(), namespace.NamespaceID, definition); len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	payload, _ := json.Marshal(definition)
	if _, err := server.compose.db.ExecContext(request.Context(), `UPDATE compose_chart SET definition=$2, version=version+1, updated_at=now() WHERE chart_id=$1 AND version=$3`, chart.ChartID, payload, version); err != nil {
		server.composeUnavailable(writer, "chart_update_failed", err)
		return
	}
	server.composeAudit(request, "compose_chart", chart.ChartID, "chart.updated", nil, map[string]any{"handle": chart.Handle})
	updated, _ := server.compose.Chart(request.Context(), namespace.NamespaceID, chart.ChartID)
	writeJSON(writer, http.StatusOK, server.chartJSON(updated, selectLanguage(request)))
}

func (server *service) cmpChartDelete(writer http.ResponseWriter, request *http.Request) {
	_, chart, ok := server.chartFor(writer, request)
	if !ok {
		return
	}
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	if version != chart.Version {
		writeVersionConflict(writer, chart.Version)
		return
	}
	if _, err := server.compose.db.ExecContext(request.Context(), `DELETE FROM compose_chart WHERE chart_id = $1`, chart.ChartID); err != nil {
		server.composeUnavailable(writer, "chart_delete_failed", err)
		return
	}
	server.composeAudit(request, "compose_chart", chart.ChartID, "chart.deleted", map[string]any{"handle": chart.Handle}, nil)
	writeJSON(writer, http.StatusOK, map[string]any{"status": "deleted"})
}

// cmpChartReport aggregates the records within the caller's own scope (CMP 12.9, 12.10). A caller
// whose roles grant no read on the module receives the outcome of CMP 2.18.
func (server *service) cmpChartReport(writer http.ResponseWriter, request *http.Request) {
	namespace, chart, ok := server.chartFor(writer, request)
	if !ok {
		return
	}
	if !namespace.Enabled {
		server.notFound(writer, "The namespace was not found.")
		return
	}
	module, err := server.compose.Module(request.Context(), server.compose.db, namespace.NamespaceID, chart.Definition.ModuleID)
	if err != nil {
		server.notFound(writer, "The chart's module was not found.")
		return
	}
	account := callerAccount(request)
	if !mayAtAll(module, account, actRead) {
		failureForbidden().write(writer)
		return
	}
	if failures := server.validateChart(request.Context(), namespace.NamespaceID, chart.Definition); len(failures) > 0 {
		writeValidationError(writer, failures...) // CMP 12.11
		return
	}
	records, err := server.compose.Records(request.Context(), module.ModuleID)
	if err != nil {
		server.composeUnavailable(writer, "chart_report_failed", err)
		return
	}
	type bucket struct {
		count  int
		values []float64
	}
	buckets := map[string]*bucket{}
	for _, record := range records {
		if !mayOn(module, account, actRead, record.Values, record.CreatedBy) {
			continue
		}
		keys := []string{}
		if chart.Definition.Dimension == "created_at" {
			keys = append(keys, record.CreatedAt.UTC().Format("2006-01-02")) // D-16: daily buckets.
		} else if value, ok := record.Values[chart.Definition.Dimension]; ok && value != nil {
			if list, ok := value.([]any); ok {
				for _, item := range list {
					keys = append(keys, fmt.Sprint(item))
				}
			} else {
				keys = append(keys, fmt.Sprint(value))
			}
		} else {
			keys = append(keys, "")
		}
		for _, key := range keys {
			entry := buckets[key]
			if entry == nil {
				entry = &bucket{}
				buckets[key] = entry
			}
			entry.count++
			if chart.Definition.Metric != "count" {
				if number, ok := toFloat(record.Values[chart.Definition.Metric]); ok {
					entry.values = append(entry.values, number)
				}
			}
		}
	}
	keys := make([]string, 0, len(buckets))
	for key := range buckets {
		keys = append(keys, key)
	}
	sort.Strings(keys)
	rows := []map[string]any{}
	for _, key := range keys {
		entry := buckets[key]
		var value any = entry.count
		if chart.Definition.Metric != "count" {
			value = aggregate(chart.Definition.Aggregation, entry.values)
		}
		var dimension any = key
		if key == "" {
			dimension = nil
		}
		rows = append(rows, map[string]any{"dimension": dimension, "value": value, "record_count": entry.count})
	}
	writeJSON(writer, http.StatusOK, map[string]any{"chart_id": chart.ChartID, "module_id": module.ModuleID,
		"dimension": chart.Definition.Dimension, "metric": chart.Definition.Metric, "aggregation": chart.Definition.Aggregation,
		"rows": rows})
}

func aggregate(kind string, values []float64) any {
	if kind == "COUNT" {
		return len(values)
	}
	if len(values) == 0 {
		return nil
	}
	result := values[0]
	sum := 0.0
	for _, value := range values {
		sum += value
		switch kind {
		case "MIN":
			result = min(result, value)
		case "MAX":
			result = max(result, value)
		}
	}
	switch kind {
	case "SUM":
		return sum
	case "AVG":
		return sum / float64(len(values))
	}
	return result
}

// ---------------------------------------------------------------------------
// Namespace export and import (CMP 18.3-18.10). References inside the document are by handle, so a
// document is portable between namespaces.

type exportField struct {
	ComposeField
	RefModuleHandle string `json:"ref_module_handle,omitempty"`
}

type exportModule struct {
	Handle      string              `json:"handle"`
	Name        string              `json:"name"`
	Labels      map[string]string   `json:"labels,omitempty"`
	Fields      []exportField       `json:"fields"`
	Permissions map[string]RoleRule `json:"permissions"`
}

type exportBlock struct {
	Kind         string         `json:"kind"`
	Title        string         `json:"title"`
	Config       map[string]any `json:"config"`
	ModuleHandle string         `json:"module_handle,omitempty"`
}

type exportPage struct {
	Handle          string            `json:"handle"`
	Title           string            `json:"title"`
	Labels          map[string]string `json:"labels,omitempty"`
	ModuleHandle    string            `json:"module_handle,omitempty"`
	Visible         bool              `json:"visible"`
	Blocks          []exportBlock     `json:"blocks"`
	NavPos          *int              `json:"navigation_position"`
	NavParentHandle string            `json:"navigation_parent_handle,omitempty"`
}

type exportChart struct {
	Handle       string            `json:"handle"`
	Name         string            `json:"name"`
	Labels       map[string]string `json:"labels,omitempty"`
	ModuleHandle string            `json:"module_handle"`
	Dimension    string            `json:"dimension"`
	Metric       string            `json:"metric"`
	Aggregation  string            `json:"aggregation"`
}

type namespaceDocument struct {
	Format  string         `json:"format"`
	Modules []exportModule `json:"modules"`
	Pages   []exportPage   `json:"pages"`
	Charts  []exportChart  `json:"charts"`
}

const namespaceDocumentFormat = "city311-compose-namespace/1"

func (server *service) buildNamespaceDocument(ctx context.Context, namespaceID string) (*namespaceDocument, error) {
	modules, err := server.compose.Modules(ctx, namespaceID)
	if err != nil {
		return nil, err
	}
	handleOf := map[string]string{}
	for _, module := range modules {
		handleOf[module.ModuleID] = module.Handle
	}
	document := &namespaceDocument{Format: namespaceDocumentFormat, Modules: []exportModule{}, Pages: []exportPage{}, Charts: []exportChart{}}
	for _, module := range modules {
		fields := []exportField{}
		for _, field := range module.Definition.Fields {
			entry := exportField{ComposeField: field}
			if field.RefModule != "" {
				entry.RefModuleHandle = handleOf[field.RefModule]
				entry.RefModule = ""
			}
			fields = append(fields, entry)
		}
		document.Modules = append(document.Modules, exportModule{Handle: module.Handle, Name: module.Definition.Name,
			Labels: module.Definition.Labels, Fields: fields, Permissions: module.Definition.Permissions})
	}
	pages, err := server.compose.Pages(ctx, namespaceID)
	if err != nil {
		return nil, err
	}
	pageHandle := map[string]string{}
	for _, page := range pages {
		pageHandle[page.PageID] = page.Handle
	}
	for _, page := range pages {
		blocks := []exportBlock{}
		for _, block := range page.Definition.Blocks {
			blocks = append(blocks, exportBlock{Kind: block.Kind, Title: block.Title, Config: block.Config, ModuleHandle: handleOf[block.ModuleID]})
		}
		document.Pages = append(document.Pages, exportPage{Handle: page.Handle, Title: page.Definition.Title, Labels: page.Definition.Labels,
			ModuleHandle: handleOf[page.Definition.ModuleID], Visible: page.Definition.Visible, Blocks: blocks,
			NavPos: page.Definition.NavPos, NavParentHandle: pageHandle[page.Definition.NavParent]})
	}
	charts, err := server.compose.Charts(ctx, namespaceID)
	if err != nil {
		return nil, err
	}
	for _, chart := range charts {
		document.Charts = append(document.Charts, exportChart{Handle: chart.Handle, Name: chart.Definition.Name, Labels: chart.Definition.Labels,
			ModuleHandle: handleOf[chart.Definition.ModuleID], Dimension: chart.Definition.Dimension, Metric: chart.Definition.Metric, Aggregation: chart.Definition.Aggregation})
	}
	return document, nil
}

func (server *service) cmpNamespaceExport(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	document, err := server.buildNamespaceDocument(request.Context(), namespace.NamespaceID)
	if err != nil {
		server.composeUnavailable(writer, "namespace_export_failed", err)
		return
	}
	server.composeAudit(request, "compose_namespace", namespace.NamespaceID, "namespace.exported", nil, map[string]any{"module_count": len(document.Modules)})
	writeJSON(writer, http.StatusOK, document)
}

// validateDocument checks the whole document before anything is stored (CMP 18.7, 18.8).
func validateDocument(document *namespaceDocument) []fieldError {
	failures := []fieldError{}
	if document.Format != namespaceDocumentFormat {
		failures = append(failures, fieldError{Field: "/format", Code: "INVALID_VALUE"})
	}
	modules := map[string]exportModule{}
	for index, module := range document.Modules {
		pointer := fmt.Sprintf("/modules/%d", index)
		if !handlePattern.MatchString(module.Handle) {
			failures = append(failures, fieldError{Field: pointer + "/handle", Code: "INVALID_FORMAT"})
		} else if _, seen := modules[module.Handle]; seen {
			failures = append(failures, fieldError{Field: pointer + "/handle", Code: "DUPLICATE"})
		}
		modules[module.Handle] = module
		if strings.TrimSpace(module.Name) == "" {
			failures = append(failures, fieldError{Field: pointer + "/name", Code: "REQUIRED"})
		}
	}
	for index, module := range document.Modules {
		pointer := fmt.Sprintf("/modules/%d", index)
		seen := map[string]bool{}
		plain := []ComposeField{}
		for fieldIndex, field := range module.Fields {
			fieldPointer := fmt.Sprintf("%s/fields/%d", pointer, fieldIndex)
			if !handlePattern.MatchString(field.Handle) || seen[field.Handle] {
				failures = append(failures, fieldError{Field: fieldPointer + "/handle", Code: "INVALID_VALUE"})
			}
			seen[field.Handle] = true
			if !slices.Contains(composeFieldTypes, field.Type) {
				failures = append(failures, fieldError{Field: fieldPointer + "/type", Code: "INVALID_VALUE"})
			}
			if field.Type == "SELECT" && len(field.Options) == 0 {
				failures = append(failures, fieldError{Field: fieldPointer + "/options", Code: "REQUIRED"})
			}
			if field.Type == "RECORD" {
				if _, ok := modules[field.RefModuleHandle]; !ok {
					failures = append(failures, fieldError{Field: fieldPointer + "/ref_module_handle", Code: "INVALID_VALUE"})
				}
			}
			plain = append(plain, field.ComposeField)
		}
		failures = append(failures, validatePermissions(module.Permissions, plain, pointer+"/permissions")...)
	}
	pages := map[string]bool{}
	for index, page := range document.Pages {
		pointer := fmt.Sprintf("/pages/%d", index)
		if !handlePattern.MatchString(page.Handle) || pages[page.Handle] {
			failures = append(failures, fieldError{Field: pointer + "/handle", Code: "INVALID_VALUE"})
		}
		pages[page.Handle] = true
		if page.ModuleHandle != "" {
			if _, ok := modules[page.ModuleHandle]; !ok {
				failures = append(failures, fieldError{Field: pointer + "/module_handle", Code: "INVALID_VALUE"})
			}
		}
		for blockIndex, block := range page.Blocks {
			if !slices.Contains(blockKinds, block.Kind) {
				failures = append(failures, fieldError{Field: fmt.Sprintf("%s/blocks/%d/kind", pointer, blockIndex), Code: "INVALID_VALUE"})
			}
			if (block.Kind == "RECORD_LIST" || block.Kind == "RECORD_DETAIL") && modules[block.ModuleHandle].Handle == "" {
				failures = append(failures, fieldError{Field: fmt.Sprintf("%s/blocks/%d/module_handle", pointer, blockIndex), Code: "INVALID_VALUE"})
			}
		}
	}
	for index, page := range document.Pages {
		if page.NavParentHandle != "" && !pages[page.NavParentHandle] {
			failures = append(failures, fieldError{Field: fmt.Sprintf("/pages/%d/navigation_parent_handle", index), Code: "INVALID_VALUE"})
		}
	}
	charts := map[string]bool{}
	for index, chart := range document.Charts {
		pointer := fmt.Sprintf("/charts/%d", index)
		if !handlePattern.MatchString(chart.Handle) || charts[chart.Handle] {
			failures = append(failures, fieldError{Field: pointer + "/handle", Code: "INVALID_VALUE"})
		}
		charts[chart.Handle] = true
		module, ok := modules[chart.ModuleHandle]
		if !ok {
			failures = append(failures, fieldError{Field: pointer + "/module_handle", Code: "INVALID_VALUE"})
			continue
		}
		if chart.Dimension != "created_at" && !slices.ContainsFunc(module.Fields, func(field exportField) bool { return field.Handle == chart.Dimension && field.Active }) {
			failures = append(failures, fieldError{Field: pointer + "/dimension", Code: "INVALID_VALUE"})
		}
		if !slices.Contains(aggregations, chart.Aggregation) {
			failures = append(failures, fieldError{Field: pointer + "/aggregation", Code: "INVALID_VALUE"})
		}
	}
	return failures
}

// cmpNamespaceImport imports a document into an empty namespace (CMP 18.6). Importing the same
// document again into the namespace it produced converges: an equivalent namespace is left as it is
// (CMP 18.10). A namespace holding anything else is refused.
func (server *service) cmpNamespaceImport(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	var document namespaceDocument
	if decodeBody(request, 8<<20, &document) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if failures := validateDocument(&document); len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	current, err := server.buildNamespaceDocument(request.Context(), namespace.NamespaceID)
	if err != nil {
		server.composeUnavailable(writer, "namespace_import_failed", err)
		return
	}
	if len(current.Modules)+len(current.Pages)+len(current.Charts) > 0 {
		if documentsEquivalent(current, &document) {
			writeJSON(writer, http.StatusOK, map[string]any{"namespace_id": namespace.NamespaceID, "status": "unchanged"})
			return
		}
		writeValidationError(writer, fieldError{Field: "", Code: "CONFLICT"})
		return
	}
	tx, err := server.compose.db.BeginTx(request.Context(), nil)
	if err != nil {
		server.composeUnavailable(writer, "namespace_import_failed", err)
		return
	}
	defer tx.Rollback()
	now := time.Now().UTC()
	moduleIDs := map[string]string{}
	for _, module := range document.Modules {
		moduleIDs[module.Handle] = randomToken("mod_")
	}
	for _, module := range document.Modules {
		fields := []ComposeField{}
		for _, field := range module.Fields {
			plain := field.ComposeField
			if field.RefModuleHandle != "" {
				plain.RefModule = moduleIDs[field.RefModuleHandle]
			}
			fields = append(fields, plain)
		}
		permissions := module.Permissions
		if permissions == nil {
			permissions = map[string]RoleRule{}
		}
		payload, _ := json.Marshal(ModuleDefinition{Name: module.Name, Labels: module.Labels, Fields: fields, Permissions: permissions})
		if _, err := tx.ExecContext(request.Context(), `INSERT INTO compose_module (module_id, namespace_id, handle, definition, version, created_at, updated_at)
			VALUES ($1,$2,$3,$4,1,$5,$5)`, moduleIDs[module.Handle], namespace.NamespaceID, module.Handle, payload, now); err != nil {
			server.composeUnavailable(writer, "namespace_import_failed", err)
			return
		}
	}
	pageIDs := map[string]string{}
	for _, page := range document.Pages {
		pageIDs[page.Handle] = randomToken("pg_")
	}
	for _, page := range document.Pages {
		blocks := []PageBlock{}
		for _, block := range page.Blocks {
			config := block.Config
			if config == nil {
				config = map[string]any{}
			}
			blocks = append(blocks, PageBlock{Kind: block.Kind, Title: block.Title, Config: config, ModuleID: moduleIDs[block.ModuleHandle]})
		}
		payload, _ := json.Marshal(PageDefinition{Title: page.Title, Labels: page.Labels, ModuleID: moduleIDs[page.ModuleHandle], Visible: page.Visible,
			Blocks: blocks, NavPos: page.NavPos, NavParent: pageIDs[page.NavParentHandle]})
		if _, err := tx.ExecContext(request.Context(), `INSERT INTO compose_page (page_id, namespace_id, handle, definition, version, created_at, updated_at)
			VALUES ($1,$2,$3,$4,1,$5,$5)`, pageIDs[page.Handle], namespace.NamespaceID, page.Handle, payload, now); err != nil {
			server.composeUnavailable(writer, "namespace_import_failed", err)
			return
		}
	}
	for _, chart := range document.Charts {
		payload, _ := json.Marshal(ChartDefinition{Name: chart.Name, Labels: chart.Labels, ModuleID: moduleIDs[chart.ModuleHandle],
			Dimension: chart.Dimension, Metric: chart.Metric, Aggregation: chart.Aggregation})
		if _, err := tx.ExecContext(request.Context(), `INSERT INTO compose_chart (chart_id, namespace_id, handle, definition, version, created_at, updated_at)
			VALUES ($1,$2,$3,$4,1,$5,$5)`, randomToken("ch_"), namespace.NamespaceID, chart.Handle, payload, now); err != nil {
			server.composeUnavailable(writer, "namespace_import_failed", err)
			return
		}
	}
	if err := tx.Commit(); err != nil {
		server.composeUnavailable(writer, "namespace_import_failed", err)
		return
	}
	server.composeAudit(request, "compose_namespace", namespace.NamespaceID, "namespace.imported", nil,
		map[string]any{"module_count": len(document.Modules), "page_count": len(document.Pages), "chart_count": len(document.Charts)})
	writeJSON(writer, http.StatusOK, map[string]any{"namespace_id": namespace.NamespaceID, "status": "imported"})
}

func documentsEquivalent(a, b *namespaceDocument) bool {
	return reflect.DeepEqual(composeNormalise(a), composeNormalise(b))
}

// ---------------------------------------------------------------------------
// Custom fields (CMP Section 15).

type customFieldInput struct {
	Key       *string           `json:"field_key"`
	Labels    map[string]string `json:"labels"`
	ModuleID  *string           `json:"module_id"`
	Type      *string           `json:"type"`
	Required  *bool             `json:"required"`
	Default   json.RawMessage   `json:"default"`
	Active    *bool             `json:"active"`
	Options   json.RawMessage   `json:"options"`
	MinLength *int              `json:"min_length"`
	MaxLength *int              `json:"max_length"`
	Min       *float64          `json:"min"`
	Max       *float64          `json:"max"`
}

func customFieldJSON(custom *CustomField, language string) map[string]any {
	options := custom.Definition.Options
	if options == nil {
		options = []ChoiceValue{}
	}
	return map[string]any{"field_key": custom.Key, "module_id": custom.Definition.ModuleID, "labels": custom.Definition.Labels,
		"label": composeLabel(custom.Definition.Labels, language, custom.Key), "type": custom.Definition.Type,
		"required": custom.Definition.Required, "default": custom.Definition.Default, "active": custom.Definition.Active,
		"options": options, "min_length": custom.Definition.MinLength, "max_length": custom.Definition.MaxLength,
		"min": custom.Definition.Min, "max": custom.Definition.Max, "version": custom.Version,
		"created_at": rfc(custom.CreatedAt), "updated_at": rfc(custom.UpdatedAt)}
}

func (server *service) cmpCustomFieldList(writer http.ResponseWriter, request *http.Request) {
	customs, err := server.compose.CustomFields(request.Context())
	if err != nil {
		server.composeUnavailable(writer, "custom_field_list_failed", err)
		return
	}
	language := selectLanguage(request)
	items := []map[string]any{}
	for _, custom := range customs {
		items = append(items, customFieldJSON(custom, language))
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

func (server *service) applyCustomFieldInput(ctx context.Context, definition *CustomFieldDefinition, input customFieldInput, create bool) []fieldError {
	failures := []fieldError{}
	if input.Labels != nil || create {
		for _, language := range []string{"EN", "ES", "VI"} {
			if strings.TrimSpace(input.Labels[language]) == "" {
				failures = append(failures, fieldError{Field: "/labels/" + language, Code: "REQUIRED"}) // CMP 15.5
			}
		}
		definition.Labels = input.Labels
	}
	if input.Type != nil {
		if !slices.Contains(customFieldTypes, *input.Type) {
			failures = append(failures, fieldError{Field: "/type", Code: "INVALID_VALUE"})
		}
		definition.Type = *input.Type
	} else if create {
		failures = append(failures, fieldError{Field: "/type", Code: "REQUIRED"})
	}
	if input.Required != nil {
		definition.Required = *input.Required
	}
	if input.Active != nil {
		definition.Active = *input.Active
	}
	if input.MinLength != nil {
		definition.MinLength = input.MinLength
	}
	if input.MaxLength != nil {
		definition.MaxLength = input.MaxLength
	}
	if input.Min != nil {
		definition.Min = input.Min
	}
	if input.Max != nil {
		definition.Max = input.Max
	}
	if len(input.Options) > 0 {
		options, ok := parseOptions(input.Options)
		if !ok {
			failures = append(failures, fieldError{Field: "/options", Code: "INVALID_FORMAT"})
		}
		definition.Options = options
	}
	if (definition.Type == "SINGLE_CHOICE" || definition.Type == "MULTI_CHOICE") && len(definition.Options) == 0 {
		failures = append(failures, fieldError{Field: "/options", Code: "REQUIRED"}) // CMP 15.4
	}
	if len(input.Default) > 0 && string(input.Default) != "null" {
		custom := CustomField{Key: "default", Definition: *definition}
		field := custom.asField()
		field.Unique, field.Active = false, true
		vc := &validationContext{ctx: ctx, server: server, module: &ComposeModule{}}
		value, code := vc.checkField(field, input.Default)
		if code != "" {
			failures = append(failures, fieldError{Field: "/default", Code: code})
		}
		definition.Default = value
	} else if string(input.Default) == "null" {
		definition.Default = nil
	}
	return failures
}

func (server *service) cmpCustomFieldCreate(writer http.ResponseWriter, request *http.Request) {
	var input customFieldInput
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	failures := []fieldError{}
	var module *ComposeModule
	if input.Key == nil || !handlePattern.MatchString(*input.Key) {
		failures = append(failures, fieldError{Field: "/field_key", Code: "INVALID_FORMAT"})
	}
	if input.ModuleID == nil {
		failures = append(failures, fieldError{Field: "/module_id", Code: "REQUIRED"})
	} else if found, err := server.compose.ModuleByID(request.Context(), *input.ModuleID); err != nil {
		failures = append(failures, fieldError{Field: "/module_id", Code: "INVALID_VALUE"})
	} else {
		module = found
	}
	definition := CustomFieldDefinition{Active: true}
	if input.ModuleID != nil {
		definition.ModuleID = *input.ModuleID
	}
	failures = append(failures, server.applyCustomFieldInput(request.Context(), &definition, input, true)...)
	if module != nil && input.Key != nil && slices.ContainsFunc(module.Definition.Fields, func(field ComposeField) bool { return field.Handle == *input.Key }) {
		failures = append(failures, fieldError{Field: "/field_key", Code: "DUPLICATE"})
	}
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	payload, _ := json.Marshal(definition)
	now := time.Now().UTC()
	if _, err := server.compose.db.ExecContext(request.Context(), `INSERT INTO compose_custom_field (field_key, definition, version, created_at, updated_at)
		VALUES ($1,$2,1,$3,$3)`, *input.Key, payload, now); err != nil {
		if isUniqueViolation(err) {
			writeValidationError(writer, fieldError{Field: "/field_key", Code: "DUPLICATE"})
			return
		}
		server.composeUnavailable(writer, "custom_field_create_failed", err)
		return
	}
	server.composeAudit(request, "custom_field", *input.Key, "custom_field.created", nil, map[string]any{"module_id": definition.ModuleID, "type": definition.Type, "active": definition.Active})
	customs, _ := server.compose.CustomFields(request.Context())
	for _, custom := range customs {
		if custom.Key == *input.Key {
			writeJSON(writer, http.StatusCreated, customFieldJSON(custom, selectLanguage(request)))
			return
		}
	}
}

func (server *service) cmpCustomFieldPatch(writer http.ResponseWriter, request *http.Request) {
	key := request.PathValue("field_key")
	customs, err := server.compose.CustomFields(request.Context())
	if err != nil {
		server.composeUnavailable(writer, "custom_field_update_failed", err)
		return
	}
	var custom *CustomField
	for _, candidate := range customs {
		if candidate.Key == key {
			custom = candidate
		}
	}
	if custom == nil {
		server.notFound(writer, "The custom field was not found.")
		return
	}
	version, ok := requireIfMatch(writer, request) // CMP 15.11
	if !ok {
		return
	}
	var input customFieldInput
	if decodeBody(request, 1<<20, &input) != nil || input.Key != nil || input.ModuleID != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if version != custom.Version {
		writeVersionConflict(writer, custom.Version)
		return
	}
	definition := custom.Definition
	failures := server.applyCustomFieldInput(request.Context(), &definition, input, false)
	if input.Type != nil && *input.Type != custom.Definition.Type {
		// CMP 15.9: previously stored values are preserved. A type change that would strand them is
		// refused rather than made.
		failures = append(failures, fieldError{Field: "/type", Code: "INVALID_VALUE"})
	}
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	payload, _ := json.Marshal(definition)
	result, err := server.compose.db.ExecContext(request.Context(), `UPDATE compose_custom_field SET definition=$2, version=version+1, updated_at=now() WHERE field_key=$1 AND version=$3`, key, payload, version)
	if err != nil {
		server.composeUnavailable(writer, "custom_field_update_failed", err)
		return
	}
	if affected, _ := result.RowsAffected(); affected == 0 {
		writeVersionConflict(writer, custom.Version+1)
		return
	}
	server.composeAudit(request, "custom_field", key, "custom_field.updated",
		map[string]any{"active": custom.Definition.Active, "required": custom.Definition.Required},
		map[string]any{"active": definition.Active, "required": definition.Required})
	customs, _ = server.compose.CustomFields(request.Context())
	for _, candidate := range customs {
		if candidate.Key == key {
			writeJSON(writer, http.StatusOK, customFieldJSON(candidate, selectLanguage(request)))
			return
		}
	}
}

// ---------------------------------------------------------------------------
// Contact categories (CMP Section 16).

func categoryJSON(category *ContactCategory, language string) map[string]any {
	return map[string]any{"code": category.Code, "labels": category.Labels, "label": composeLabel(category.Labels, language, category.Code),
		"active": category.Active, "updated_at": rfc(category.UpdatedAt)}
}

func (server *service) cmpCategoryList(writer http.ResponseWriter, request *http.Request) {
	categories, err := server.compose.ContactCategories(request.Context())
	if err != nil {
		server.composeUnavailable(writer, "category_list_failed", err)
		return
	}
	language := selectLanguage(request)
	items := []map[string]any{}
	for _, category := range categories {
		items = append(items, categoryJSON(category, language))
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

var categoryCode = handlePatternUpper()

func handlePatternUpper() func(string) bool {
	return func(value string) bool {
		if len(value) < 1 || len(value) > 64 {
			return false
		}
		for _, char := range value {
			if !(char >= 'A' && char <= 'Z') && !(char >= '0' && char <= '9') && char != '_' {
				return false
			}
		}
		return true
	}
}

func (server *service) cmpCategoryCreate(writer http.ResponseWriter, request *http.Request) {
	var input struct {
		Code   *string           `json:"code"`
		Labels map[string]string `json:"labels"`
		Active *bool             `json:"active"`
	}
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	failures := []fieldError{}
	if input.Code == nil || !categoryCode(*input.Code) {
		failures = append(failures, fieldError{Field: "/code", Code: "INVALID_FORMAT"})
	}
	for _, language := range []string{"EN", "ES", "VI"} {
		if strings.TrimSpace(input.Labels[language]) == "" {
			failures = append(failures, fieldError{Field: "/labels/" + language, Code: "REQUIRED"}) // CMP 16.4
		}
	}
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	active := input.Active == nil || *input.Active
	labels, _ := json.Marshal(input.Labels)
	if _, err := server.compose.db.ExecContext(request.Context(), `INSERT INTO compose_contact_category (code, labels, active, position, updated_at)
		VALUES ($1,$2,$3,(SELECT coalesce(max(position),0)+1 FROM compose_contact_category),now())`, *input.Code, labels, active); err != nil {
		if isUniqueViolation(err) {
			writeValidationError(writer, fieldError{Field: "/code", Code: "DUPLICATE"})
			return
		}
		server.composeUnavailable(writer, "category_create_failed", err)
		return
	}
	server.composeAudit(request, "contact_category", *input.Code, "contact_category.created", nil, map[string]any{"code": *input.Code, "active": active})
	categories, _ := server.compose.ContactCategories(request.Context())
	for _, category := range categories {
		if category.Code == *input.Code {
			writeJSON(writer, http.StatusCreated, categoryJSON(category, selectLanguage(request)))
			return
		}
	}
}

func (server *service) cmpCategoryPatch(writer http.ResponseWriter, request *http.Request) {
	code := request.PathValue("category_code")
	var input struct {
		Labels map[string]string `json:"labels"`
		Active *bool             `json:"active"`
	}
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	categories, err := server.compose.ContactCategories(request.Context())
	if err != nil {
		server.composeUnavailable(writer, "category_update_failed", err)
		return
	}
	var category *ContactCategory
	for _, candidate := range categories {
		if candidate.Code == code {
			category = candidate
		}
	}
	if category == nil {
		server.notFound(writer, "The contact category was not found.")
		return
	}
	before := map[string]any{"active": category.Active, "labels": category.Labels}
	if input.Labels != nil {
		for _, language := range []string{"EN", "ES", "VI"} {
			if strings.TrimSpace(input.Labels[language]) == "" {
				writeValidationError(writer, fieldError{Field: "/labels/" + language, Code: "REQUIRED"})
				return
			}
		}
		category.Labels = input.Labels
	}
	if input.Active != nil {
		category.Active = *input.Active
	}
	labels, _ := json.Marshal(category.Labels)
	// CMP 16.6: deactivating a category changes only the category; accounts keep what they carry.
	if _, err := server.compose.db.ExecContext(request.Context(), `UPDATE compose_contact_category SET labels=$2, active=$3, updated_at=now() WHERE code=$1`, code, labels, category.Active); err != nil {
		server.composeUnavailable(writer, "category_update_failed", err)
		return
	}
	server.composeAudit(request, "contact_category", code, "contact_category.updated", before, map[string]any{"active": category.Active, "labels": category.Labels})
	category.UpdatedAt = time.Now().UTC()
	writeJSON(writer, http.StatusOK, categoryJSON(category, selectLanguage(request)))
}
