package main

import (
	"encoding/json"
	"os"
)

// Uses exactly the compiled vocabulary and embedded catalogue sources served by the product.
func finCatalogueDefinitions() int {
	var translation, sysTranslation any
	if json.Unmarshal(catalogueBytes, &translation) != nil || json.Unmarshal(sysCatalogueJSON, &sysTranslation) != nil {
		return 1
	}
	value := map[string]any{"controlled_vocabularies": vocabularies("EN"), "translation_catalogue": map[string]any{"public": translation, "system": sysTranslation}, "contextual_help_catalogue": map[string]any{"default_language": readCatalogue().DefaultLanguage, "help": readCatalogue().Help, "contexts": sysHelpContexts}}
	if json.NewEncoder(os.Stdout).Encode(value) != nil {
		return 1
	}
	return 0
}
