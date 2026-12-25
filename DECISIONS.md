# Decisions

## Open requirements

A product has a name, description, category, and any number of tags. The brief asks for description search and for finding a product without its exact name, so search reads the name and the description. Name matches rank higher. Descriptions carry the distinctive words (`rainfly`, `standing height`, `bear-resistant`).

Search is case-insensitive, stemmed English full-text search. If that finds nothing, trigram word similarity runs so a partial or mistyped word still hits. Trigram is a fallback: using it on every query pulled “rain cover” into a search for `rainfly`. Multiple tags use AND: every selected tag must be present. That narrows a catalog. Category is a single choice. Empty search with no filters lists the catalog by name.

Unknown category or tag slugs return no rows. Invalid page values fall back to page 1. Queries longer than 200 characters are truncated. The HTML form and `/api/products/` share the same query parser.

## Design choices

PostgreSQL is the database. At catalog size, `ILIKE '%term%'` cannot use a normal B-tree index and scans the table. A stored `tsvector` with a GIN index, kept current by a trigger, keeps description search on an index. `pg_trgm` GIN indexes cover partial words.

Rejected: SQLite for a zero-setup demo. It would hide the access path this assignment asks about. Rejected: Elasticsearch. It is the right tool later, and extra moving parts for a catalog that PostgreSQL can still serve. Rejected: loading every product into the browser and filtering in JavaScript.

The list view paginates at 12 rows, `select_related`s the category, and `prefetch_related`s tags. Filters and search run in one queryset.

## At 500,000 products

Keep the same schema. The GIN indexes and the category index are the plan. Pagination stays mandatory. `COUNT(*)` on a wide search can become the slow part; the next step is an estimated count or a “next page” cursor instead of page numbers. Deep `OFFSET` also gets expensive; keyset pagination on `(rank, id)` would replace it. Tag AND filters stay cheap while the tag table stays small. If ranking quality or write volume outgrows PostgreSQL, move search to a dedicated engine and keep PostgreSQL as the source of truth.

`python manage.py seed_catalog --bulk N` inserts generated rows for local checks. The sample catalog does not load 500,000 products.

## AI

I used Cursor to scaffold the project, write tests, and draft this note. I kept PostgreSQL instead of a SQLite default, required AND for tags, and added trigram matching after full-text search alone missed partial words. I also required the search vector to be maintained by a trigger so admin edits and bulk inserts stay consistent.

## Left out, and time

Left out: accounts, cart, images, typo correction beyond trigrams, synonym dictionaries, and a production deploy. Time spent: about three hours.
