# TarantulaSMM API clients (Python, PHP, Node.js)

Small, dependency-free clients for the [TarantulaSMM](https://tarantulasmm.com/) SMM panel API (v2).
Each client is a single file you can copy into your project.

- **API endpoint:** `https://tarantulasmm.com/api/v2` (HTTP `POST`, JSON responses)
- **Official API reference:** <https://tarantulasmm.com/api>
- **Guide with more examples:** [SMM panel API guide](https://tarantulasmm.com/smm-panel-api)
- **Price:** using the API is free; you only pay for the orders you place.

## What the API can do

| Action | Parameters | Client method (Python / PHP / Node) |
|---|---|---|
| `services` | — | `services()` |
| `add` | `service`, `link`, `quantity` + type-specific fields | `add_order()` / `addOrder()` |
| `status` | `order` or `orders` (up to 100, comma-separated) | `status()`, `multi_status()` / `multiStatus()` |
| `refill` | `order` or `orders` (up to 100) | `refill()`, `multi_refill()` / `multiRefill()` |
| `refill_status` | `refill` or `refills` (up to 100) | `refill_status()` / `refillStatus()`, `multi_refill_status()` / `multiRefillStatus()` |
| `cancel` | `orders` (up to 100) | `cancel()` |
| `balance` | — | `balance()` |

Every request also sends your API key as `key`. You can find the key in your account after you
[sign up](https://tarantulasmm.com/signup).

## Quick start

Keep your API key out of your code. All examples read it from an environment variable:

```bash
export TARANTULASMM_API_KEY="your_api_key"
```

### Python (3.7+, standard library only)

```python
import os
from tarantulasmm import TarantulaSMM

api = TarantulaSMM(os.environ["TARANTULASMM_API_KEY"])

print(api.balance())                     # {'balance': '...', 'currency': 'USD'}
services = api.services()                # list of services with rate, min, max, refill, cancel
order = api.add_order(service=1, link="https://www.instagram.com/example", quantity=100)
print(api.status(order["order"]))        # charge, start_count, status, remains, currency
```

### PHP (7.0+, curl extension)

```php
require 'TarantulaSMM.php';

$api = new TarantulaSMM(getenv('TARANTULASMM_API_KEY'));

print_r($api->balance());
$order = $api->addOrder(1, 'https://www.instagram.com/example', 100);
print_r($api->status($order['order']));
```

### Node.js (18+, no dependencies)

```js
const { TarantulaSMM } = require('./tarantulasmm');

const api = new TarantulaSMM(process.env.TARANTULASMM_API_KEY);

(async () => {
  console.log(await api.balance());
  const order = await api.addOrder(1, 'https://www.instagram.com/example', 100);
  console.log(await api.status(order.order));
})();
```

Full runnable examples: [`python/example.py`](python/example.py), [`php/example.php`](php/example.php),
[`node/example.js`](node/example.js).

## Order types with extra fields

Some services need more than `link` and `quantity`. Pass the extra fields as keyword arguments
(Python), an `$extra` array (PHP) or an `extra` object (Node.js):

| Service type | Extra fields |
|---|---|
| Default (drip-feed) | `runs`, `interval` (minutes) |
| Custom Comments | `comments` (one per line, no `quantity`) |
| Mentions with Hashtags | `usernames`, `hashtags` |
| Mentions Custom List | `usernames` (no `quantity`) |
| Mentions Hashtag | `hashtag` |
| Mentions User Followers | `username` |
| Mentions Media Likers | `media` |
| Comment Likes | `username` |
| Poll | `answer_number` |
| Invites from Groups | `groups` |
| Subscriptions | `username`, `min`, `max`, `delay`, optional `posts`, `old_posts`, `expiry` (d/m/Y) |

Python example with drip-feed:

```python
api.add_order(service=1, link="https://www.tiktok.com/@example/video/123", quantity=1000, runs=5, interval=60)
```

Python example with custom comments:

```python
api.add_order(service=2, link="https://www.instagram.com/p/example", comments="Nice!\nGreat post")
```

## Errors

When the API answers with `{"error": "..."}`, the clients raise an exception
(`TarantulaSMMError` in Python and Node.js, `TarantulaSMMException` in PHP).
Bulk actions (`orders`, `refills`) return per-item results; an item with a problem
has its own `error` field, and the client returns the whole list so you can check each item.

## Order statuses

`status` returns one of: `Pending`, `In progress`, `Processing`, `Completed`, `Partial`, `Canceled`.
For a `Partial` order, `remains` shows how many were not delivered.

## Using TarantulaSMM as a provider for your own panel

If you run your own SMM panel, you can add TarantulaSMM as an API provider with the endpoint
`https://tarantulasmm.com/api/v2` and your API key. The API follows the common SMM panel v2 format.
See the [SMM reseller panel guide](https://tarantulasmm.com/smm-reseller-panel).

## Tests

The tests run each client against a local mock server (no real API calls, no API key needed):

```bash
python3 tests/test_clients.py
```

PHP and Node.js tests run automatically when `php` and `node` are installed.

## License

MIT. See [LICENSE](LICENSE).
