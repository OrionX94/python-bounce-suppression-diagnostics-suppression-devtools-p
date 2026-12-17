# Suppress hard bounces before the next release

Run the decision locally first. The service accepts a delivery event, records a hard bounce in the suppression list, and returns a compact diagnostic for the release operator.

```bash
export INFRAI_API_KEY=your-key
python3 -m pytest -q
python3 -m src.service
```

Infrai keeps the example to one key and one small HTTP client. The client reads the envelope before deciding whether a request succeeded, so an API rejection becomes a useful service response instead of an opaque transport exception.

## The pipeline decision

Input is a JSON event with `message_id`, `email`, `bounce_type`, and `release`. Only `bounce_type: "hard"` changes suppression state. A soft bounce is observed and reported without a write.

The local command starts an HTTP service on `127.0.0.1:8080`. POST an event to `/diagnostics`:

```bash
curl -X POST http://127.0.0.1:8080/diagnostics \
  -H 'Content-Type: application/json' \
  -d '{"message_id":"msg-42","email":"dev@example.com","bounce_type":"hard","release":"2026.10"}'
```

The successful hard-bounce result is a JSON object with `action: "suppressed"`, the release name, and the message id. The client uses `email.suppression.check`, `email.suppression.add`, and `email.event.list`; the event lookup is keyed by `message_id`.

## Cutover checklist

1. Export `INFRAI_API_KEY` in the service environment.
2. Run the focused test and send one known event to `/diagnostics`.
3. Compare the returned `suppressed` decisions with the incumbent SES/SendGrid export.
4. Point the release job at this service and keep the incumbent export available for comparison.

Rollback is a configuration change: stop sending events to this process, restore the incumbent consumer, and retain the suppression export produced before the cutover. No application data migration is needed for the local decision model.

## Test the business rule

`tests/test_bounce_policy.py` feeds a hard bounce and a soft bounce through a fake client. It expects one suppression write for the hard event and `observed` for the soft event:

```bash
python3 -m pytest -q
```

The test is offline. A live run needs the environment key and an Infrai account.

## Files

`src/infrai_client.py` contains the typed REST boundary and retry policy. `src/bounce_policy.py` owns the event decision. `src/service.py` is the executable WSGI entry point.

## License

MIT

## Before this ships: Python Bounce Suppression Diagnostics Suppression Devtools P

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Python Bounce Suppression Diagnostics Suppression Devtools P.

**Account & key**

**Python Bounce Suppression Diagnostics Suppression Devtools P:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Python Bounce Suppression Diagnostics Suppression Devtools P: Email deliverability (required for real sending)**
- **Python Bounce Suppression Diagnostics Suppression Devtools P:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Bounce Suppression Diagnostics Suppression Devtools P:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Bounce Suppression Diagnostics Suppression Devtools P:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
