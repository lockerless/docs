# Organisations: share with a team, not a copy

A password that two people need should not exist twice. An **organisation** is a named group; joining it is a
**membership** that carries a **role**, and reach over credentials follows from that role — never from a copy.

```mermaid
flowchart LR
  subgraph org["organisation: acme"]
    O["owner<br/>(first member)"]
    M["maintainer"]
    U["user"]
  end
  O -->|"adds people,<br/>mints owners"| M
  O -->|"adds people"| U
  M -->|"adds up to maintainer"| U
  N["non-member"] -.->|"sees nothing"| org
```

## The three roles

| Role | Can | Cannot |
| --- | --- | --- |
| `owner` | add people, change roles, mint another owner | be removed as the **last** owner (`409`) |
| `maintainer` | add people, promote up to `maintainer` | mint an owner (`403`) |
| `user` | see the organisation and its member count | add people, see the roster (`403`) |

Two rules hold regardless of role: the **slug is unique** across the installation (two organisations can never
claim one name, like a GitHub org), and a **membership never carries a secret** — only reach.

## Use it

```bash
# 1. create the team — you become its first owner
curl -s -X POST https://api.lockerless.com/api/v1/orgs \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"slug":"acme","name":"ACME sp. z o.o."}'
# {"ok":true,"slug":"acme","name":"ACME sp. z o.o.","role":"owner","username":"tom","members":1}

# 2. add a colleague; the address is used once, here
curl -s -X POST https://api.lockerless.com/api/v1/orgs/acme/members \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"email":"bob@example.com","role":"maintainer","username":"bob"}'

# 3. see where you belong
curl -s https://api.lockerless.com/api/v1/orgs -H "Authorization: Bearer $TOKEN"
```

```json
{"ok": true, "orgs": [{"slug": "acme", "name": "ACME sp. z o.o.", "role": "owner", "username": "tom",
  "members": 2, "roster": [{"username": "tom", "role": "owner"}, {"username": "bob", "role": "maintainer"}]}]}
```

The roster is only present for an `owner` or `maintainer`. A plain `user` sees `members` (a number) and nothing
else — and **no listing ever contains an e-mail address**. A member is a `username`: the one you chose, or the
local part of the address. Your address is traded once, when you are added, and is never published again.

!!! note "Why no addresses"
    An address is both an identifier and a privacy leak. A team roster answers "who is here and what may they do";
    it does not need to answer "how do I mail them". `org.list` returns usernames, `project.list` will return
    project names — the address belongs to the sign-in, not to the listing.

## What this unlocks

```mermaid
flowchart LR
  P["project<br/>(see Projects)"] --> A["organisation: client"]
  P --> B["organisation: subcontractor"]
  A -->|"admin adds<br/>specific people"| P
  B -->|"admin adds<br/>specific people"| P
  P -->|"project members<br/>lease"| S["credentials in the vault"]
```

A project can belong to **several** organisations at once — a client's and a subcontractor's — which is how real
engagements work. But belonging to one of those organisations **does not** put you in the project: an organisation
owner (or a project owner) adds the specific people who may lease through it, so a new joiner or a contractor hired
for another job inherits nothing.

!!! warning "Organisation membership is not project access"
    `org.list` shows you which projects exist; it never makes you a member of them. The answer to "who can use this
    project" is the project's own roster, written deliberately by an owner — see [Projects](projects.md).

## Operations

- [`org.create`](operations.md), [`org.member.add`](operations.md), [`org.list`](operations.md) — person-only;
  service tokens and anonymous callers are refused.
- Every change is audited as `org.create`, `org.member.add` or `org.member.update`, naming the organisation, the
  username and the role — never the address.

Related: [Security](security.md) (what is never logged), [Services](services.md) (lease-around-call),
[Audit](audit.md) (one trace across calls).
