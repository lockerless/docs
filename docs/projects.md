# Projects: one credential, two companies

An engagement rarely sits inside one company. A **project** is the unit that answers "which credentials does this
work use", and it can belong to **several organisations at once** — the client's and the subcontractor's — without
either side copying a key.

```mermaid
flowchart LR
  subgraph acme["organisation: acme"]
    A1["ann (owner)"]
    A2["ben (maintainer)"]
  end
  subgraph clientco["organisation: clientco"]
    C1["cid (user)"]
  end
  P["project: billing<br/>home=acme"]
  E["entry: stripe-key<br/>owner=ann"]
  A1 -->|"project.create"| P
  A2 -->|"project.share<br/>api_key"| P
  C1 -->|"project.lease"| P
  P -.->|"reference,<br/>never a copy"| E
```

## The three operations

| Operation | REST | Who |
| --- | --- | --- |
| `project.create` | `POST /api/v1/orgs/{slug}/projects` `{project, name, orgs}` | `owner`/`maintainer` of the home org, and of **every** org listed in `orgs` |
| `project.share` | `POST /api/v1/projects/{slug}/entries` `{entry, field, owner}` | any member for their own entry; a colleague's entry needs `owner` plus the policy below |
| `project.lease` | `POST /api/v1/projects/{slug}/lease` `{entry, field, origin, purpose, ttl, trace_id}` | any member of **any** associated organisation |

```bash
# client + subcontractor in one project
curl -s -X POST https://api.lockerless.com/api/v1/orgs/acme/projects \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"project":"billing","name":"Billing integration","orgs":"clientco"}'

# share one field; the entry keeps its owner
curl -s -X POST https://api.lockerless.com/api/v1/projects/billing/entries \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"entry":"stripe-key","field":"api_key"}'

# a member of clientco, not in acme, gets one short-lived lease
curl -s -X POST https://api.lockerless.com/api/v1/projects/billing/lease \
  -H "Authorization: Bearer $CLIENT_TOKEN" -H 'Content-Type: application/json' \
  -d '{"entry":"stripe-key","field":"api_key","origin":"https://api.stripe.com","purpose":"charge 4200","ttl":30,"trace_id":"job-42.step-1"}'
```

## What a project can and cannot do

```mermaid
flowchart TD
  Q["project.lease"] --> M{"member of an<br/>associated org?"}
  M -->|no| X1["403 forbidden"]
  M -->|yes| S{"entry shared<br/>in that field?"}
  S -->|no| X2["403 forbidden"]
  S -->|yes| O{"origin matches<br/>the entry?"}
  O -->|no| X3["403 invalid_origin"]
  O -->|yes| L["credential-lease.v1<br/>15-300 s, never a reveal"]
```

The project decides **whether**, never **how**: `project.lease` hands the same `Lease::grant` as `lease.issue`, so
origin binding, the ttl window and the never-reveal rule are inherited rather than re-implemented.

- **sharing moves no ownership** — the project holds a reference (`owner_sub`, entry, field), so leaving a project or
  an organisation costs nobody a credential;
- **no silent participation** — bringing an organisation into a project requires leading it too;
- **service tokens and outsiders are refused**; the audit names the project and the person
  (`actor = project:billing:cid`), never an address;
- `org.list` names the projects of each organisation, so discovery needs no extra operation.

## Policy switches

| Config `policy` key | Default | Effect |
| --- | --- | --- |
| `maintainer_can_share_foreign_entries` | `true` | a maintainer may share a colleague's entry into a project (set `false` to require the owner) |
| `require_approval_for_sensitive` | `false` | reserved for entries marked sensitive; the key is read today and takes effect with that flag |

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
