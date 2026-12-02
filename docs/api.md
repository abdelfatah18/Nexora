# API (v1) - base path `/api/v1/`

Every response: `{ "success": bool, "message": str, "data": ... }`.
Errors: `{ "success": false, "message": str, "errors": ... }`.
Lists add `"pagination": { count, page, page_size, next, previous }` (`?page=`, `?page_size=` max 100).

## Auth
| Method | Path | Notes |
|---|---|---|
| POST | `auth/register/` | `email, password, first_name?, last_name?, phone?, organization_name?` -> returns tokens; creates org + owner membership when `organization_name` is sent |
| POST | `auth/login/` | `email, password` -> `access, refresh, user` |
| POST | `auth/refresh/` | `refresh` -> new `access` (+ rotated `refresh`) |
| POST | `auth/logout/` | `refresh` -> blacklisted |
| GET  | `auth/me/` | user + `organizations: [{organization_id, name, slug, role}]` |

Send `Authorization: Bearer <access>`.

## Tenant context
Tenant-scoped endpoints use the organization from the `X-Organization-ID` header.
If the user belongs to exactly one organization the header is optional.
No organization -> 403. Several organizations and no header -> 400. Not a member -> 403.

## Roles
`viewer < agent < manager < admin < owner`.
Reads: viewer+. Create/update: agent+. Delete customers/tags: manager+.
Notes: edit/delete own note, or manager+. Members and org settings: admin+.

## Organizations
| Method | Path | Min role |
|---|---|---|
| GET/POST | `organizations/` | any user (POST makes you owner) |
| GET/PATCH | `organizations/current/` | viewer / admin |
| GET | `organizations/{id}/members/` | admin |
| PATCH/DELETE | `organizations/{id}/members/{membership_id}/` | admin (owner rules enforced; last owner protected) |

## CRM
| Method | Path | Min role |
|---|---|---|
| GET/POST | `customers/` | viewer / agent |
| GET/PUT/PATCH/DELETE | `customers/{id}/` | viewer / agent / agent / manager (delete is soft) |
| GET/POST | `customers/{id}/notes/` | viewer / agent |
| PATCH/DELETE | `customers/{id}/notes/{note_id}/` | author or manager+ |
| GET/POST | `customers/{id}/contacts/` | viewer / agent |
| PATCH/DELETE | `customers/{id}/contacts/{contact_id}/` | agent |
| GET/POST | `tags/` | viewer / agent |
| PATCH/DELETE | `tags/{id}/` | agent / manager |

Customer list filters: `q` (name/email/phone/company), `status`, `source`, `assigned_to`, `tag`,
`ordering` (`created_at`, `first_name`, `lead_score`, `last_contact_at`, prefix `-` for descending).

## Breaking changes from the old backend
- `customers/{id}/update/` and `customers/{id}/delete/` are gone: use PUT/PATCH/DELETE on `customers/{id}/`.
- `organizations/organizations/` is now `organizations/`.
- Tags and organization names are no longer globally unique.
