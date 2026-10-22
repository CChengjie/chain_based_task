package main

import (
	_ "embed"
	"encoding/json"
)

// The embedded copy is the delivered annex, so the binary remains self-contained.
//
//go:embed translation-catalogue.json
var catalogueBytes []byte

type translationCatalogue struct {
	Content         map[string]map[string]string            `json:"content"`
	Mail            map[string]map[string]map[string]string `json:"mail"`
	DefaultLanguage string                                  `json:"default_language"`
	Languages       []string                                `json:"languages"`
	Help            map[string]map[string]string            `json:"help"`
	Statuses        map[string]map[string]string            `json:"service_request_status"`
}

func readCatalogue() translationCatalogue {
	var c translationCatalogue
	if err := json.Unmarshal(catalogueBytes, &c); err != nil {
		panic(err)
	}
	return c
}
