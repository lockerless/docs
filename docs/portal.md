# Integrate a new portal

A new portal or service in the Heyasa ecosystem needs three things: who the user is, where its secrets
live, and how it tells the owner that something happened. Each has one public description.

| Need | Service | Machine description |
| --- | --- | --- |
| sign-in | [Personauth](https://docs.personauth.com/) | <https://personauth.com/.well-known/openid-configuration> |
| secrets | Lockerless | <https://lockerless.com/openapi.json> · <https://lockerless.com/api/v1/contract> |
| owner notifications | [TellMesh](https://tellmesh.com/developers/) | <https://tellmesh.com/developers/openapi.json> |

The API origin is **`https://lockerless.com`**. `api.lockerless.com` only redirects there (308).

## 1. Sign people in with Personauth

Use the authorization code flow with PKCE for the browser and the device grant for a CLI. The client
id and redirect URI come from the Personauth operator; the [overview](https://docs.personauth.com/)
lists the endpoints and lifetimes. A person's Personauth access token is accepted by Lockerless as
`Authorization: Bearer …`.

## 2. Keep the portal's secrets in Lockerless

The portal's owner stores each key once, bound to the one origin it may be used against:

```bash
curl -s -X PUT https://lockerless.com/api/v1/secrets/stripe-live \
  -H "Authorization: Bearer $PERSON_TOKEN" -H "Content-Type: application/json" \
  -d '{"origin":"https://api.stripe.com","field":"api_key","value":"sk_live_…"}'
```

The owner then issues the portal a service token limited to the entries it needs. It can lease, never
reveal:

```bash
curl -s -X POST https://lockerless.com/api/v1/tokens \
  -H "Authorization: Bearer $PERSON_TOKEN" -H "Content-Type: application/json" \
  -d '{"label":"my-portal","entries":["stripe-live"],"days":90}'
```

At call time the portal leases the value for a few seconds and drops it afterwards
([Services](services.md) shows the helper):

```bash
curl -s -X POST https://lockerless.com/api/v1/secrets/stripe-live/lease \
  -H "Authorization: Bearer $LK_SVC_TOKEN" -H "Content-Type: application/json" \
  -d '{"origin":"https://api.stripe.com","field":"api_key","purpose":"charge order 7","ttl":60}'
```

Teams share entries through [organisations](organizations.md) and [projects](projects.md) instead of
copying keys.

## 3. Notify the owner through TellMesh

The owner issues the portal a TellMesh token with scope `notify` and stores it in Lockerless like any
other key. The portal then sends `POST https://tellmesh.com/gw/v1/notify` with a title, an optional
body and an `https://` link. The notification reaches only the owner's own browsers. Limits and error
codes are on the [TellMesh developer page](https://tellmesh.com/developers/).

## 4. Check the integration

Every description above is public and needs no sign-in. With
[cotutorial](https://cotutorial.com) the same checks run as one tutorial:
`cotutorial verify service-oauth-personauth` probes the Personauth discovery and device grant, and
`env-secrets-to-lockerless` moves an existing `.env` into the vault behind one owner approval.
