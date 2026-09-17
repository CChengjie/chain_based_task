# C311-03 check flow

## C31103-ATT-01 — validation before request creation
- **Source/status:** 7.7.1, 9.4.1-9.4.3, 11.6.2/11.6.5(c), 14.1.1 upload DELTA.
- **Actor/seed:** anonymous resident plus authorized API client; isolated run; valid and invalid test files; initial request count known.
- **Actions:** submit 0, 1, 5 valid attachments; boundary 10 MiB and 120-char path-stripped name; negative 6 files, oversized, disallowed MIME and bad filename; exercise malformed API attachment.
- **Oracle:** allowed media list and limits hold; rejected attachment does not create request (count unchanged); successful submission associates files; UI gives field-level validation while preserving other valid values.
- **Atomicity/side effects:** no partially submitted request or accessible invalid attachment; no assertion about internal staging artifacts. Cleanup only isolated run; remove test files through supported user operation or reset.
- **Final ref:** `Resident request lifecycle`.

## C31103-ATT-02 — authorized download and persistence
- **Source/status:** 9.4.4(a), 13.3.1-13.3.2 INHERITED.
- **Actor/seed:** request viewer inside scope and non-viewer outside scope.
- **Actions/oracle:** download via supported product control; compare content bytes/metadata; restart only app container and download again.
- **Negative:** out-of-scope actor cannot download by direct address; no byte leak. Cleanup disposable request/volume.
- **Final ref:** `Resident request lifecycle`, `Runtime and preservation`, `Authentication and role scope`.

## C31103-SOURCE-GAP-01 — staged receipt lifecycle
Receipt expiry and orphan cleanup have no numeric/source oracle. Log as unresolved source gap; exclude receipt IDs/GC timing from customer score.
