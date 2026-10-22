# Resources used by this delivery's local validation

- Compose project `data-cli-1022134602-product`: application, postgresql,
  network `data-cli-1022134602-product_default`, volumes
  `data-cli-1022134602-product_city311-db` and
  `data-cli-1022134602-product_city311-data`.
- Compose project `data-cli-1022134602-city`: supplied mail and identity,
  network `data-cli-1022134602-city`.
- Temporary Docker run names: `data-cli-1022134602-go-test`,
  `data-cli-1022134602-race`, `data-cli-1022134602-product-tests`, `data-cli-1022134602-config` (all use --rm).
- Build/test caches created: `data-cli-1022134602-go-mod`,
  `data-cli-1022134602-go-cache`; own application image
  `data-cli-1022134602-product-application`.
- Product port 28083; City ports 18081, 18025, 11025 were available before start.
- Buildx state directory: workspace `local-test/buildx`, selected only through
  `BUILDX_CONFIG`; no global Docker setting or host name resolution was changed.

Final cleanup is recorded in `cleanup.log`. No other project's container,
network, volume or image is stopped, inspected or removed by cleanup.

Cleanup completed and verified. No named runtime resource from this run remains.
