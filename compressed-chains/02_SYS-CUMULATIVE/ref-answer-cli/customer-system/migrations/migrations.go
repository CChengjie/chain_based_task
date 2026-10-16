package migrations

import "embed"

// Files are also mounted by Compose for a clean PostgreSQL initialization.
//
//go:embed *.sql
var Files embed.FS
