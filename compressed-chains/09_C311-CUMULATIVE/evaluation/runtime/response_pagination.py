#!/usr/bin/env python3
"""Bounded aggregation of actual HTTP response pages; no HTTP/auth substitution.

The runner performs each request using its real transport and retains per-page
request evidence. This controller rejects malformed pagination, cycles, duplicate
identifiers and failures, and publishes aggregate content only after completion.
"""
import argparse
import json
from pathlib import Path
import urllib.parse


class PaginationError(ValueError):
    pass


def accept_page(state, response, status, path, evidence, *, max_pages=20, max_items=2000, id_field="account_id", max_token_bytes=8192):
    if status != "200":
        raise PaginationError("page returned HTTP " + str(status))
    if not isinstance(response, dict) or not isinstance(response.get("items"), list) or "next_page_token" not in response:
        raise PaginationError("page must provide items array and explicit next_page_token")
    if len(response["items"]) > 100:
        raise PaginationError("page exceeded product maximum 100")
    token = response["next_page_token"]
    if token is not None and (not isinstance(token, str) or not token or len(token.encode("utf-8")) > max_token_bytes or any(ord(c) < 32 for c in token)):
        raise PaginationError("next_page_token must be null or a bounded nonempty string without controls")
    state = state or {"items": [], "seen_tokens": [], "seen_ids": [], "pages": [], "first_metadata": {key: value for key, value in response.items() if key != "items"}}
    if len(state["pages"]) >= max_pages:
        raise PaginationError("page limit exceeded before completion")
    ids = []
    for row in response["items"]:
        if not isinstance(row, dict) or not isinstance(row.get(id_field), str) or not row[id_field]:
            raise PaginationError("page row lacks actual nonempty identifier " + id_field)
        identifier = row[id_field]
        if identifier in state["seen_ids"] or identifier in ids:
            raise PaginationError("duplicate identifier across actual response pages")
        ids.append(identifier)
    if len(state["items"]) + len(response["items"]) > max_items:
        raise PaginationError("aggregate item budget exceeded")
    if token is not None and (token in state["seen_tokens"] or not response["items"]):
        raise PaginationError("cursor cycle or empty nonterminal page")
    state["items"].extend(response["items"])
    state["seen_ids"].extend(ids)
    state["pages"].append({"evidence": evidence, "http_status": status, "row_count": len(response["items"]), "request_path": path})
    if token is None:
        aggregate = {**state["first_metadata"], "items": state["items"], "next_page_token": None}
        return state, {"complete": True, "aggregate": aggregate, "pages": state["pages"]}
    if len(state["pages"]) >= max_pages:
        raise PaginationError("page budget exhausted with nonterminal cursor")
    state["seen_tokens"].append(token)
    parsed = urllib.parse.urlsplit(path)
    if parsed.scheme or parsed.netloc or not parsed.path.startswith("/") or parsed.fragment:
        raise PaginationError("pagination must remain on the same public path/origin")
    query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    query = [(key, value) for key, value in query if key != "page_token"]
    query.append(("page_token", token))
    next_path = urllib.parse.urlunsplit(("", "", parsed.path, urllib.parse.urlencode(query), ""))
    return state, {"complete": False, "next_path": next_path, "pages": state["pages"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("state", "response", "result", "aggregate"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--status", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--max-items", type=int, default=2000)
    parser.add_argument("--id-field", default="account_id")
    args = parser.parse_args()
    try:
        if not 1 <= args.max_pages <= 100 or not 1 <= args.max_items <= 10000:
            raise PaginationError("invalid bounded pagination configuration")
        state = json.loads(args.state.read_text()) if args.state.exists() else None
        if args.response.stat().st_size > (4 << 20):
            raise PaginationError("actual page body exceeded 4 MiB observation budget")
        response = json.loads(args.response.read_text())
        state, result = accept_page(state, response, args.status, args.path, args.evidence, max_pages=args.max_pages, max_items=args.max_items, id_field=args.id_field)
        args.state.write_text(json.dumps(state))
        if result["complete"]:
            args.aggregate.write_text(json.dumps(result.pop("aggregate")))
        args.result.write_text(json.dumps(result))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        # Tokens/response bodies never enter the error reason.
        reason = str(error) if isinstance(error, PaginationError) else "invalid actual page response/state"
        args.result.write_text(json.dumps({"complete": False, "error": reason}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
