package main

import (
	"os"
	"strconv"
	"strings"
	"unicode/utf8"
)

// DATA work-order 3.1-3.4: validate added active inputs before listening.
func validateDATAConfig() string {
	if utf8.RuneCountInString(os.Getenv("GATEWAY_SINK_SECRET")) < 32 {
		return "GATEWAY_SINK_SECRET"
	}
	if strings.TrimSpace(os.Getenv("OAUTH_AUDIENCE")) == "" {
		return "OAUTH_AUDIENCE"
	}
	if _, err := strconv.Atoi(os.Getenv("EXPORT_PAGE_SIZE_DEFAULT")); err != nil {
		return "EXPORT_PAGE_SIZE_DEFAULT"
	}
	if size := dataDefaultPageSize(); size < 1 || size > 100 {
		return "EXPORT_PAGE_SIZE_DEFAULT"
	}
	return ""
}

func dataDefaultPageSize() int {
	raw := os.Getenv("EXPORT_PAGE_SIZE_DEFAULT")
	if raw == "" {
		return 50
	}
	size, _ := strconv.Atoi(raw)
	return size
}
