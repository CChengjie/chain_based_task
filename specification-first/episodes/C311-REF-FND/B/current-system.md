# City311 current system

Description version: 2026.1

This document describes the product repository supplied with work order FND.

## Service setting

City311 will provide municipal non-emergency service and customer-relationship capabilities. The City will receive the product source over a sequence of independently assessed deliveries. The current work order identifies the capability due in this delivery.

This delivery establishes the whole server foundation on which the later City311 business capabilities are built: a source-built server component, its persistent PostgreSQL deployment, the operational diagnostics required before any business API is introduced, the migration and provisioning foundation for product records, and the localised public help and vocabulary used by the portal.

## Product repository

The supplied product tree is `B/customer-system/`.

It contains a repository readme and an ignore rule for local build output. These are the complete contents of the starting product tree.

No application source, executable, container build, composed deployment, data store, database migration, generated asset, or browser application has yet been delivered.

No City311 or Corteza API, health route, release command, metrics endpoint, schema migration, persisted record, translation, seeded account, role, credential, or external-system connection is present.

## Existing operation and data

The starting product tree has no runnable product behavior and contains no product data.

The work order and supplied runtime reside outside the product tree. They provide delivery context and interfaces; they contain no product implementation.
