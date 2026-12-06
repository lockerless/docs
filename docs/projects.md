# Projects: one credential, two companies

An engagement rarely sits inside one company. A **project** is the unit that answers "which credentials does this
work use", and it can belong to **several organisations at once** — the client's and the subcontractor's — without
either side copying a key.

Crucially, a project is **staffed explicitly**: belonging to an organisation the project touches does *not* open it.
An organisation owner (or a project owner) adds the specific people who may lease through it, because an
organisation-wide default would hand every new joiner every past and future project of that organisation.

```mermaid
flowchart LR
  subgraph acme["organisation: acme"]
    A1["ann (owner)"]
    A2["ben (maintainer)"]
  end
  subgraph clientco["organisation: clientco"]
    C1["cid (user)"]
  end
  P["project: billing<br/>home=acme<br/>members: ann, ben, cid"]
  E["entry: stripe-key<br/>owner=ann"]
  A1 -->|"project.create"| P
  A1 -->|"project.member.add cid"| P
  A2 -->|"project.share api_key"| P
  C1 -->|"project.lease"| P
  P -.->|"reference,<br/>never a copy"| E
```

## The five operations

| Operation | REST | Who |
| --- | --- | --- |
| `project.create` | `POST /api/v1/orgs/{slug}/projects` `{project, name, orgs}` | `owner`/`maintainer` of the home org, and of **every** org listed in `orgs` |
| `project.member.add` | `POST /api/v1/projects/{slug}/members` `{email, role, username}` | a project `owner`/`maintainer`, or an `owner`/`maintainer` of one of the project's organisations |
| `project.member.remove` | `DELETE /api/v1/projects/{slug}/members/{email}` | the same admins; the last project owner cannot be removed |
| `project.share` | `POST /api/v1/projects/{slug}/entries` `{entry, field, owner}` | any project member for their own entry; a colleague's entry needs `owner` plus the policy below |
| `project.lease` | `POST /api/v1/projects/{slug}/lease` `{entry, field, origin, purpose, ttl, trace_id}` | **project members only** |

```bash
# client + subcontractor in one project; ann becomes its first owner and only member
curl -s -X POST https://api.lockerless.com/api/v1/orgs/acme/projects \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"project":"billing","name":"Billing integration","orgs":"clientco"}'

# cid is in clientco but not in the project — no access yet
curl -s -X POST https://api.lockerless.com/api/v1/projects/billing/lease \
  -H "Authorization: Bearer $CID_TOKEN" -H 'Content-Type: application/json' \
  -d '{"entry":"stripe-key","field":"api_key","origin":"https://api.stripe.com","purpose":"charge","ttl":30}'
# 403 {"error":"forbidden","message":"Nie dodano Cię do tego projektu; …"}

# the organisation admin adds exactly the person who needs it
curl -s -X POST https://api.lockerless.com/api/v1/projects/billing/members \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"email":"cid@client.example","role":"member","username":"cid"}'

# share one field; the entry keeps its owner
curl -s -X POST https://api.lockerless.com/api/v1/projects/billing/entries \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"entry":"stripe-key","field":"api_key"}'

# now the lease works — one origin, 15–300 s
curl -s -X POST https://api.lockerless.com/api/v1/projects/billing/lease \
  -H "Authorization: Bearer $CID_TOKEN" -H 'Content-Type: application/json' \
  -d '{"entry":"stripe-key","field":"api_key","origin":"https://api.stripe.com","purpose":"charge 4200","ttl":30,"trace_id":"job-42.step-1"}'
```

## What a project can and cannot do

```mermaid
flowchart TD
  Q["project.lease"] --> M{"are you a<br/>project member?"}
  M -->|no| X1["403 forbidden<br/>org membership is not enough"]
  M -->|yes| S{"entry shared<br/>in that field?"}
  S -->|no| X2["403 forbidden"]
  S -->|yes| O{"origin matches<br/>the entry?"}
  O -->|no| X3["403 invalid_origin"]
  O -->|yes| L["credential-lease.v1<br/>15-300 s, never a reveal"]
```

The project decides **whether**, never **how**: `project.lease` hands the same `Lease::grant` as `lease.issue`, so
origin binding, the ttl window and the never-reveal rule are inherited rather than re-implemented.

- **the roster is deliberate** — `project_members` is the only source of project access; joining an organisation adds
  nothing to any project;
- **only colleagues can be added** — the invitee must already be a member of one of the project's organisations, and a
  plain project `member` cannot staff the project;
- **sharing moves no ownership** — the project holds a reference (`owner_sub`, entry, field), so leaving a project or
  being removed costs nobody a credential; the next lease is simply refused;
- **the last project owner is safe** — demote or remove the only owner and you get `409`;
- **service tokens and outsiders are refused**; the audit names the project and the person
  (`actor = project:billing:cid`), never an address;
- `org.list` names the projects of each organisation, so discovery needs no extra operation.

## A share with a deadline

A project share is a reference, so it can also end on its own. `days` makes it expire; `project.share` reports the
deadline and the audit keeps it:

```bash
curl -s -X POST https://api.lockerless.com/api/v1/projects/billing/entries \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"entry":"stripe-key","field":"api_key","days":21}'
# {"ok":true,"project":"billing","entry":"stripe-key","field":"api_key","owner":"ann","expires_at":"2026-12-27T…"}
```

Past the deadline a lease answers `403 share_expired` — not `forbidden` and not silence, so the caller knows to ask for
a new share. Re-sharing with `days` resets the clock; omitting `days` (or `0`) means "until revoked".

## Sensitive entries need their owner

Mark an entry with `sensitive` when a colleague leasing it would be worse than an inconvenience:

```bash
curl -s -X PUT https://api.lockerless.com/api/v1/secrets/stripe-live \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"origin":"https://api.stripe.com","field":"api_key","value":"sk_live_…","sensitive":true}'
```

With `require_approval_for_sensitive` on, a lease somebody else asks for — through a grant or through a project —
answers `403 pending_approval`. The **owner's own lease always works**, and with the policy off (the default) the flag
changes nothing. Like `ttl_days`, the argument is explicit: a `put` without `sensitive` keeps the current flag, so an
ordinary update cannot quietly unprotect an entry.

!!! note "What this does and does not do today"
    It refuses the foreign lease honestly instead of silently leaking the secret. An approval inbox — a request the
    owner can accept so the lease then succeeds — is the next slice. Until then the owner's options are to lease it
    themselves, share the field explicitly, or clear the flag.

## Policy switches

| Config `policy` key | Default | Effect |
| --- | --- | --- |
| `maintainer_can_share_foreign_entries` | `true` | a project `owner`/`maintainer` may share a colleague's entry (set `false` to require the owner) |
| `require_approval_for_sensitive` | `false` | an entry marked `sensitive` cannot be leased by anyone but its owner: a foreign lease answers `403 pending_approval` |

```php
// private/lockerless.config.php
return [
    // …
    'policy' => ['maintainer_can_share_foreign_entries' => false],
];
```

!!! note "Strict mode is one config line, not one migration"
    The default is the less restrictive behaviour you asked for. Turning it off changes nothing in the data: the
    same share request simply answers `403` until the entry's owner shares it.

Related: [Organisations](organizations.md), [Services](services.md), [Audit](audit.md), [Security](security.md).
