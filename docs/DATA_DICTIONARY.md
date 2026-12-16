# Canonical data dictionary

**T02.2 · SYN-INR-v1 · Synthetic data only**

This is the logical contract for the [SRS](SRS.md) under [ADR-0001](decisions/0001-synthetic-mvp.md). The three inputs are orders, settlement entries and bank transactions. CSV and XLSX use the same meanings after confirmed mapping. Names below describe canonical values, not mandatory source headers or database columns. See the [worked examples](WORKED_EXAMPLES.md).

## Current synthetic-1 CSV loading policy

The engine accepts UTF-8 with or without a BOM, LF or CRLF, up to 20 MiB,
100,000 data rows and 200 columns per file. Row 1 is the header. Use a single
line per record and unique headers. Required column names must match exactly.
Column order is flexible. Extra columns are ignored. Repeated posting IDs are
compared using all canonical fields after normalization. Conflicts remain
quarantined. Posting and bank rows are processed in ID order, retaining their
original CSV row numbers and input hashes for evidence.

Trim surrounding whitespace on IDs, references, category and enums, including
currency. Keep internal characters and case. Never use fuzzy matching.
Reject wrong-case enums because changing case could hide an incorrect source
mapping. Use exact INR, ISO YYYY-MM-DD calendar dates and plain decimals
with at most two fractional digits. Prefix negatives with a minus sign.
Remove thousands separators, currency symbols and parentheses before import.

Call `engine.validation_errors(files)` with a filename-to-bytes mapping for a
plain list of blocking CSV diagnostics. Structural errors stop parsing that
file. Validly shaped files report all invalid cell locations. Reconciliation
raises `engine.CSVValidationError` for a blocking CSV error before publishing
any result. Quarantined missing or conflicting identities stay in the run
summary. Unknown order references remain in `unmatched_entry_ids`.

## Current synthetic-1 return contract

For the December fixtures this section takes precedence over the legacy field names below.
An order item with status `RETURNED_PARTIAL` or `RETURNED_FULL` and a covered `REFUND`
posting verifies an event keyed by `order_item_id` and a nonblank `return_id`.
One event permits the manifest `return_allowance` (INR 20.00) across all distinct
`RETURN_DEDUCTION` postings. Replayed rows count once. Positive offsets with the same
event key reduce the debit total. REC-006 delta equals net debits minus the allowance.
REC-002 and REC-006 share `amount_tolerance` (INR 1.00). Only excess strictly above
tolerance qualifies, and the full excess counts once.

An unresolved deduction stays in `unverified_returns` with classification
`UNVERIFIED_RETURN`, PARTIAL evidence and debit rows. Count one case per unresolved
item and event pair or one per unidentified posting when the ID is blank. Report
the debit row count separately. These cases contribute no finding or overcharge.
The original signed postings still contribute to payout controls.

## Reading a record

| Type | Canonical meaning |
| --- | --- |
| ID | Opaque, case-sensitive text. Preserve leading zeros and punctuation. Reject empty required IDs, surrounding whitespace and lossy numeric conversions. Never infer identity from an amount or date. |
| Money | Signed decimal string with a period, up to 15 integer digits and up to four fractional digits. No grouping, exponent or currency symbol. Use decimal arithmetic from text and SQL DECIMAL(19,4). Reject overflow or excess scale without clipping. API money stays a decimal string. |
| Posted money | Money on the INR ledger or bank statement, exact to paise. Extra trailing zeros are allowed. Quarantine nonzero sub-paise digits instead of rounding source postings. |
| Instant | ISO 8601 date and time with Z or an explicit offset. Preserve the original value and normalize to UTC. Reject unresolvable local times or missing offsets. A date alone cannot establish a deadline. |
| Enum | One of the listed canonical values. Preserve original text. Do not infer an unknown value from a similar label. |

**Required** means a missing or malformed value quarantines the source row. An unmapped required column blocks import. **Optional** means absent or blank becomes null. **Conditional** means the described use needs this field. Missing conditional evidence blocks that use and marks affected coverage incomplete. A malformed supplied value is never silently converted to null. Preserve raw fields and record the reason for quarantine or uncertainty. A literal zero is known. Null, an absent entry and a net of zero are different.

## Shared context and lineage

The server binds organization and run context. An uploaded value cannot select a tenant or grant access. Each source row inherits its verified batch context. Only synthetic aliases and references are permitted.

| Field | Type | Presence | Meaning |
| --- | --- | --- | --- |
| organization_id | ID | Required, server | Tenant boundary for every lookup, reference and allocation. |
| store_id | ID | Required | Source/store scoped to the organization. Bank scope must be confirmed for the batch. |
| currency | Enum | Required | INR only. Quarantine other currencies and mark coverage incomplete. No conversion. |
| file_id, file_sha256 | ID, 64 hex digits | Required, server | Private file and original byte hash. A hash establishes byte identity only. |
| batch_id, mapping_version, parser_version | ID | Required, server | Import identity, confirmed mapping and parser revision. |
| record_index | Positive integer | Conditional, CSV | One-based logical data record after the header. Quoted newlines stay in one record. Keep physical line ranges when known. |
| sheet_name, row_number | Text, positive integer | Conditional, XLSX | Original sheet and one-based physical row including header positions. |
| component_index | Positive integer | Required, normalized | One-based ordinal within a source record. Several entries may share a row. Count its disposition only once. |

Use organization, store and currency as the scope for all business keys below. Keep the file, batch, locator and component as lineage even for overlapping exports. Same key and identical content across overlapping exports represent one business event after verification. Retain both source references. Conflicting versions remain unresolved. Never discard rows or collapse equal amounts by value.

## Orders

One item per order row. Key within scope is (order_id, item_id). The item is the matching unit even when several items share an order. An item ID is mandatory in this synthetic format. Do not manufacture one from a row number.

| Field | Type | Presence | Meaning |
| --- | --- | --- | --- |
| order_id | ID | Required | Order reference, shared by its items. |
| item_id | ID | Required | Stable line identifier within the order. |
| ordered_at | Instant | Required | Time placed. Never the assumed delivery time. |
| status | Enum | Required | PENDING, DELIVERED, PARTIALLY_RETURNED, RETURNED or CANCELLED at the snapshot cutoff. |
| delivered_at | Instant | Conditional | Needed for delivered and returned items. Cannot precede ordered_at. Missing delivery evidence prevents a due decision. |
| proceeds | Money | Required | Nonnegative item proceeds before discounts, tax, refunds and fees. |
| discount | Money | Conditional | Nonpositive seller-funded discount. |
| tax | Money | Conditional | Signed tax component of seller entitlement, separate from proceeds. No inferred statutory rate. |
| refund | Money | Conditional | Nonpositive total refund for this item through the cutoff, included once. |
| credit | Money | Conditional | Nonnegative independently supported credit outside proceeds. |
| return_id | ID | Optional | Independent return reference if one event explains the refund. Multiple events require separate verified event evidence before testing duplicates. |

Delivered and returned items are eligible when the lifecycle and dates are supported. Pending and cancelled items are excluded with a reason. Use explicit zeroes for known absent components. If a necessary component or applicable rule is unknown, expected net stays null even when actual postings are known. A return does not by itself prove a duplicate.

## Settlement entries

One signed component per entry. Key within scope is entry_id. Each payout groups many entries. A payout total is separate from its constituent postings and cannot be added to them.

| Field | Type | Presence | Meaning |
| --- | --- | --- | --- |
| entry_id | ID | Required | Unique posting identity, distinct from an order or return event. |
| payout_id | ID | Required | Settlement group, shared with an explicitly referenced bank movement. |
| settled_at | Instant | Required | Ledger posting time used for statement coverage. |
| entry_type | Enum | Required | SALE and CREDIT are positive, FEE and REFUND are negative. TAX and ADJUSTMENT are signed. REVERSAL offsets the referenced original. |
| amount | Posted money | Required | Signed seller movement. Reject a sign inconsistent with type. No second negation. |
| order_id, item_id | ID | Conditional | Both identify an item. An order-only link needs a unique supported allocation. Payout-only postings can contribute to the payout without automatic item attribution. |
| return_id | ID | Conditional | Required to establish which return a refund debit concerns. Missing identity prevents REC-006 confirmation. |
| adjustment_ref | ID | Conditional | Adjustment provenance or original entry reference for a reversal. Require opposite sign and a supported allocation before offsetting a charge. |

## Bank transactions

One posted movement per row. Key within scope is (account_alias, transaction_id). Never import account numbers as aliases.

| Field | Type | Presence | Meaning |
| --- | --- | --- | --- |
| account_alias | ID | Required | Fictional account label. |
| transaction_id | ID | Required | Stable bank movement reference. |
| posted_at | Instant | Required | Bank posting time. It does not reset the settlement window. |
| amount | Posted money | Required | Credit positive, debit negative. A reversal is a separate movement with opposite sign. |
| payout_id | ID | Optional | Trusted payout reference when supplied. A missing reference requires independent allocation evidence or the movement stays unmatched. |
| reversal_of | ID | Conditional | Original transaction in the same account for a reversal. Retain both rows. |

## Run controls and outputs

These values come from the immutable run snapshot, independent synthetic rules and deterministic calculations. They are not a fourth upload.

| Field | Type | Meaning |
| --- | --- | --- |
| run_id, batch_ids | ID, set of IDs | Authorized snapshot and frozen input batches including their parser and mapping versions. |
| rule_version, effective_from, effective_to | ID, instants | Independent rule provenance. Apply the version covering delivery in the half-open effective interval. Multiple applicable versions or none prevent a supported expectation. |
| as_of | Instant | Inclusive observation cutoff. Ignore later events for this run. A later event requires a new snapshot. |
| coverage_start, coverage_end | Instants per source | Declared interval [start, end). Track missing segments, filters and affected quarantine separately. First and last observed rows alone cannot prove coverage. |
| due_at | Instant or null | Delivery plus the applicable elapsed duration in UTC. REC-001 requires as_of strictly after due_at and complete settlement coverage from delivery through as_of inclusive. |
| expected_net | Posted money or null | Sum the signed order components and independently derived signed fee under the pinned rounding policy. Never infer the fee from the ledger. |
| actual_net | Posted money or null | Sum fully supported signed item allocations through the cutoff. Missing or ambiguous evidence leaves actual unknown. An explicit, fully evidenced zero balance is valid. |
| delta, tolerance | Posted money, nullable delta | Item delta is expected_net minus actual_net, null if either is unknown. REC-002 and REC-006 use the same nonnegative tolerance on each supported component excess. Flag the full excess strictly above tolerance. Negative delta is never a loss. |
| payout_net, bank_net | Posted money or null | Signed totals per payout for complete ledger entries and allocated bank movements respectively. Label partial subtotals separately. Never match a single item directly to the bank total. |
| allocation_id, source_ref, target_ref | ID, scoped keys | Unique allocation linking an entry to an order item or a bank movement to a payout. Cite its supporting reference and retain source lineage. |
| allocated_amount | Posted money | Signed portion of the source movement assigned to this target. Use exact paise and the same sign as the source. |
| impact_group_id | ID | One economic shortfall per group. Count overlapping rule findings once. Exclude unknown or unresolved impacts from aggregates and disclose the exclusion. |

For split or combined movements require explicit signed allocations. The allocated amounts plus the unallocated remainder must equal each source amount, with no reuse. Keep unmatched remainders visible. Under REC-001 cite the triggering item, cutoff, filters, snapshot, statement coverage and absence query. Do not insert a zero settlement or report a REC-002 delta for that absence. Under REC-006 compare distinct supported debits net of linked reversals against the independent return allowance. Keep evidence sufficiency, human review and verified receipt separate as defined in the [SRS](SRS.md).
