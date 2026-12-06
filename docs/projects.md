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

!!! note "The owner has an answer path"
    `approval.request` asks for one lease, `approval.list` shows the inbox, `approval.decide` approves (a window of
    minutes, **one** lease) or denies. One approval buys exactly one lease — it is a permission to ask once more, not
    a standing grant. The lease audit records which approval allowed it.

### Asking, and answering

```bash
# the caller asks for one lease and names the owner (or the project that shares the entry)
curl -s -X POST https://api.lockerless.com/api/v1/approvals \
  -H "Authorization: Bearer $CID" -H 'Content-Type: application/json' \
  -d '{"entry":"stripe-key","field":"api_key","owner":"ann@acme.example","purpose":"charge 4200"}'
# {"ok":true,"id":7,"status":"pending","owner":"ann","reused":false}

# the owner sees it, then approves a five-minute window for exactly one lease
curl -s https://api.lockerless.com/api/v1/approvals -H "Authorization: Bearer $ANN"
curl -s -X POST https://api.lockerless.com/api/v1/approvals/7/decide \
  -H "Authorization: Bearer $ANN" -H 'Content-Type: application/json' \
  -d '{"decision":"approve","minutes":5}'
# {"ok":true,"status":"approved","expires_at":"…","single_use":true}
```

| Operation | Who | Effect |
| --- | --- | --- |
| `approval.request` | any signed-in person | opens a pending request; asking twice returns the **same** one (no inbox flooding) |
| `approval.decide` | the **entry owner** only | `approve` → window of 15 min by default (240 max), **one** lease; `deny` closes it; a decided request is final (`409`) |
| `approval.list` | both sides | owner `incoming`, requester `outgoing`, by username, entry, field, status, `used` |

The inbox never carries an address, and an approval never widens scope: it names one field of one entry, and the lease
still has to pass origin binding, the ttl window and the entry/share expiry checks.

### Being told, not polling

An inbox is only useful if the owner looks. Configure one webhook and the vault announces `approval.requested`,
`approval.approved` and `approval.denied`:

```php
// private/lockerless.config.php
'notify' => ['webhook_url' => 'https://hooks.example/lockerless', 'timeout' => 3],
```

A notification is a **side effect, never a dependency**: with no channel the request is simply silent
(`notified: false, channel: "none"`), and an unreachable or slow endpoint is recorded as `notify.failed` in the owner's
audit while the caller still gets `pending`. The payload carries an event, an entry, a field, an approval id and
usernames — never a secret and never an address.

## Who can reach this entry

A share can be created by somebody else — an organisation admin, or a project maintainer under the policy switch — so
the owner needs a way to look. `secret.shares` is that view: every grant and every project share naming the entry,
owner only, with usernames instead of addresses.

```bash
curl -s https://api.lockerless.com/api/v1/secrets/stripe-key/shares -H "Authorization: Bearer $TOKEN"
# {"ok":true,"name":"stripe-key","summary":{"grants":1,"projects":1},"shares":[
#   {"kind":"grant","id":3,"field":"api_key","grantee":"ben","expires_at":"2026-12-13T…","active":true},
#   {"kind":"project","id":1,"field":"api_key","project":"billing","project_name":"Billing integration",
#    "added_by":"ben","expires_at":null,"active":true}]}
```

| Row | Carries | `active` means |
| --- | --- | --- |
| `grant` | `grantee` (username), `field`, `expires_at` | not revoked **and** not expired |
| `project` | `project`, `project_name`, `added_by` (username), `field`, `expires_at` | not revoked and not past its deadline |

Two deliberate choices: only the owner can ask (anyone else gets `404`, so the endpoint is not an existence oracle), and
a revoked or expired share **stays in the list** as `active: false` — "it used to be shared and is not any more" is
exactly the question an owner is trying to answer.

```bash
lockerless shares --name stripe-key     # same view from the CLI
lockerless shares --all                 # every share you own, one list
```

The `--all` form is `shares.list` (`GET /api/v1/shares`): one flat row per share across all your entries, with a
summary of how many entries and how many shares are still active, ordered by entry and kind so two access reviews can
be diffed. It is owner-only by construction — the queries filter on the calling subject — so nobody sees someone else's
reach, and a person with no shares gets an empty list rather than an error.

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
