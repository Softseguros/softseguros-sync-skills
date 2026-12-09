# Tools del MCP «Softseguros Sync» (`/mcp`)

Nombre, parámetros y descripción de cada tool, tal como el servidor los entrega al modelo.
Generado con `scripts/render_tool_catalog.py`; no se edita a mano.

## `search_policies(carrier: Optional[str] = None, search: Optional[str] = None, policy_number: Optional[str] = None, start_date_from: Optional[str] = None, start_date_to: Optional[str] = None, end_date_from: Optional[str] = None, end_date_to: Optional[str] = None, status: Optional[PolicyStatus] = None, policy_pdf_status: Optional[PolicyPdfStatus] = None, page: int = 1, limit: int = 20)`

[Insurance Sync] Search the agency's normalized policies, newest start date first
(limit default 20, max 50). One row per coverage period: a renewal is another row.

search: partial, case-insensitive match on the policy number, holder and insured name or
document, product name or code, the carrier's own status text, the risk label (e.g. a plate)
and the grouper. One text, not several words for several fields.
policy_number: exact match with the stored number; use search when the format may differ.
carrier: the exact carrier slug in lowercase (sura, bolivar, hdi, allianz…), not its name.
Date filters are YYYY-MM-DD and correspond to the coverage window (vigencia):
start_date_* = vigencia inicio, end_date_* = vigencia fin (e.g. end_date_from/end_date_to for ISO week 2026-07-20 .. 2026-07-26).
status (one value): active|pre_renewal|renewed|expired|not_renewed|cancelled|pending|unknown.
pre_renewal is an issued renewal that has not started; renewed is a period that already has
a successor; active lasts until 10 days after the end date.
policy_pdf_status: pending|queued|linked|not_found|error — filter by linked PDF state.
There is no filter by policy type: read policy_type (individual|collective) in each row.
Rows carry raw_data (what the carrier sent) and are large: ask for the limit you need.
unique_key (for get_policy / download_policy_pdf) is opaque: copy it from a row.

## `get_policy(unique_key: str)`

[Insurance Sync] Get one normalized policy of the agency by its unique_key.

unique_key is opaque: copy it from a search_policies row (or from previous_cycle_unique_key /
next_cycle_unique_key of another period of the same policy); never build it from the number.

## `search_payments(carrier: Optional[str] = None, search: Optional[str] = None, policy_number: Optional[str] = None, due_date_from: Optional[str] = None, due_date_to: Optional[str] = None, status: Optional[str] = None, page: int = 1, limit: int = 20)`

[Insurance Sync] Search the agency's normalized payments: the portfolio (cartera) each
carrier reports, one row per installment or receipt (limit default 20, max 50).

search: partial, case-insensitive match on the policy number, payment reference, invoice
number, payer name or document, and product name or code.
policy_number: exact match. carrier: the exact carrier slug in lowercase.
Date filters are YYYY-MM-DD (inclusive UTC day bounds). For due / "vencen",
use due_date_from / due_date_to. status is an exact-match free string as stored
by the carrier (e.g. Pendiente for HDI); not a closed enum: search without it first to
see the values in use. Rows carry amount, balance, days_overdue and raw_data.

## `search_sellers(query: Optional[str] = None, active: Optional[bool] = True)`

[Insurance Sync] List the agency's sellers (vendedores), to find the seller_id of a person.

query: part of the name, without caring about accents or case ("perez" finds "Pérez"). active: true (the
default) lists only active sellers, false only inactive ones, null both. Returns sellers [{seller_id,
name, active, default_commission {pct, base} or null}] (at most 50) and total. Two sellers with a similar
name: ask the person which one before using a seller_id. An inactive seller cannot be added to a policy.

## `get_policy_sellers(unique_key: str)`

[Insurance Sync] The sellers stored on one policy cycle (unique_key from search_policies).

Returns version, origin and sellers [{seller_id, name, active, pct, base, fixed_amount, source,
in_split}]. base is what pct applies to: net_premium (prima neta), agency_commission (comisión de la
agencia) or agency_net_received (comisión neta recibida). The pct of different sellers do not add up to
100: each is over its own base. in_split marks a reparto (a pool shared by several sellers). source says
where pct came from: seller_rule, seller_default, all_sellers_rule, default_rule or manual. An empty list
at version 0 means nobody assigned sellers.

## `preview_policy_sellers(unique_key: str, seller_ids: List[str])`

[Insurance Sync] What adding sellers to a policy would do, without saving anything.

unique_key from search_policies; seller_ids (1 to 10) from search_sellers. Returns the sellers the policy
has now (version, sellers, as get_policy_sellers) and proposed [{seller_id, name, active,
already_on_policy, would_be_added, pct, base, source}]: the pct and base the agency's commission rules
give each seller on this policy. Show this to the person and wait for their explicit yes before
add_policy_sellers. A seller with active false cannot be added: leave it out.

## `add_policy_sellers(unique_keys: List[str], seller_ids: List[str])`

[Insurance Sync] Add sellers to policies (1 to 50 unique_keys, 1 to 10 seller_ids). Saves at once.

Only call it after preview_policy_sellers and the person's explicit yes. Each seller the policy does not
have yet is appended with the pct and base the rules give it there (the ones the preview showed); the
sellers already on the policy, their pct and their repartos are left exactly as they are. Every seller
must be active, else nothing is saved. Returns requested, updated [{unique_key, version, sellers}],
already_had (policies that had every seller), skipped_missing (no policy of the agency) and
skipped_conflict (somebody changed the policy's sellers meanwhile, or its stored list cannot be extended:
read it with get_policy_sellers and tell the person). To change a pct or remove a seller use
set_policy_sellers; a reparto is changed in the web app.

## `set_policy_sellers(unique_key: str, expected_version: int, sellers: List[Dict[str, Any]])`

[Insurance Sync] Replace the sellers of one policy cycle: change a pct or base, remove or add a seller.
Saves at once.

expected_version: the version get_policy_sellers (or preview_policy_sellers) answered; if the sellers
changed since, nothing is saved: read them again and show the person. sellers: the WHOLE list that must
remain, at most 10, each {seller_id, pct?, base?, fixed_amount?}; a seller left out is removed, [] removes
every seller. A seller already on the policy keeps the pct, base and fixed_amount the entry leaves out; a
new seller without pct or base gets what the agency's rules give it (as in preview_policy_sellers). base:
net_premium, agency_commission or agency_net_received. fixed_amount: an amount instead of the %, null
clears it. A policy with a reparto (in_split) is refused: that is changed in the web app. Before calling
it, show the person the list before and after and wait for their explicit yes. Returns version, sellers,
changed (false when the list was already that one), added and removed (names).

