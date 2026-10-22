package main

import (
	_ "embed"
	"encoding/json"
)

//go:embed translation-catalogue.json
var catalogueBytes []byte

type translationCatalogue struct {
	DefaultLanguage string                                  `json:"default_language"`
	Help            map[string]map[string]string            `json:"help"`
	Statuses        map[string]map[string]string            `json:"service_request_status"`
	Content         map[string]map[string]string            `json:"content"`
	Mail            map[string]map[string]map[string]string `json:"mail"`
}

func readCatalogue() translationCatalogue {
	var catalogue translationCatalogue
	if err := json.Unmarshal(catalogueBytes, &catalogue); err != nil {
		panic(err)
	}
	return catalogue
}
