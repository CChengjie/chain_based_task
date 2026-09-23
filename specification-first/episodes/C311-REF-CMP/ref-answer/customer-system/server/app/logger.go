package app

import (
	"encoding/json"
	"io"
	"sync"
	"time"
)

type JSONLogger struct {
	writer io.Writer
	mu     sync.Mutex
}

func NewJSONLogger(writer io.Writer) *JSONLogger {
	return &JSONLogger{writer: writer}
}

func (logger *JSONLogger) Event(level, component, event string, fields map[string]any) {
	record := map[string]any{
		"time":      time.Now().UTC().Format(time.RFC3339Nano),
		"level":     level,
		"component": component,
		"event":     event,
	}
	for key, value := range fields {
		record[key] = value
	}

	logger.mu.Lock()
	defer logger.mu.Unlock()
	_ = json.NewEncoder(logger.writer).Encode(record)
}
