# KAYAN

A storefront that actually works: catalogue, accounts, bag, checkout, order history, reviews
and an admin back office, on a real database, with a test suite and a one-command Docker setup.

It exists to be read as much as used. Everything below is code written for this repository: no
template, no starter kit, no copied theme. The product photographs are real, from Pexels, under
a licence that allows commercial use (see [Photo credits](#photo-credits)).

![Storefront](docs/screenshots/01-home-desktop.png)

## What is here

**Shopping**
- 25 products across five categories, each with a real photograph, description and specs
- Catalogue with search, category filter, price range, four sort orders and pagination
- Product pages with stock state, "sold" counts, a star rating, a rating histogram and reviews
- Reviews from signed-in customers: one per person per product, with a star score and a title
- Bag that survives a guest session and folds into the account bag on sign-in
- Checkout with server-side validation, an order confirmation page and order history

**Accounts and admin**
- Registration and sign-in, scrypt-hashed passwords, sessions that rotate on sign-in
- Two roles: customer and admin, enforced on every admin route
- Admin overview: revenue, orders, average order value, a 14-day revenue chart, best sellers,
  low-stock list, newest reviews and unanswered messages, all computed from the database
- Product create/edit/delete, inline stock edits, order list with status changes,
  message inbox with a "handled" toggle, and an audit log of every change and sign-in

**Content**
- About, Contact (writes to the database and appears in the admin inbox), Returns and Terms

**Underneath**
- SQLite schema in `app/schema.sql`, parameterised queries only, integer cents for money
- JSON API at `/api/v1` sharing the same validation and session rules as the HTML
- 70 pytest tests covering auth, roles, catalogue, bag, checkout, stock, reviews, the API and
  the security controls
- Docker Compose with a non-root container, a healthcheck and a named volume for the database

## Screenshots

These are plain screenshots of the running application: 1440x900 for desktop and 390x844 for a
phone, at 1x, with nothing added to the image afterwards. `scripts/screenshots.py` drives the
browser through a real session: it registers an account, adds two products, checks out with the
sandbox card, then signs in as the admin. The catalogue shot is a full-page capture. Files are in
`docs/screenshots/`.

### Storefront

| | |
|---|---|
| ![Home](docs/screenshots/01-home-desktop.png) | ![Catalogue](docs/screenshots/02-catalogue-desktop.png) |
| Home | The catalogue, full page: 25 products, filters, sorting |
| ![Search](docs/screenshots/03-catalogue-search-desktop.png) | ![Product](docs/screenshots/04-product-desktop.png) |
| "lamp" typed into the search box: 3 results, one sold out, one low on stock | Product page with photograph, stock and sold count |
| ![Reviews](docs/screenshots/05-product-reviews-desktop.png) | ![Bag](docs/screenshots/06-cart-desktop.png) |
| Rating histogram and customer reviews, the newest one 2 stars | The bag, with quantity editing |
| ![Checkout](docs/screenshots/07-checkout-desktop.png) | ![Confirmation](docs/screenshots/08-order-confirmation-desktop.png) |
| Checkout with the sandbox card | Order confirmation |
| ![Orders](docs/screenshots/09-account-orders-desktop.png) | ![Contact](docs/screenshots/10-contact-desktop.png) |
| Account order history | Contact form, saved to the database |

### Pages and admin

| | |
|---|---|
| ![About](docs/screenshots/11-about-desktop.png) | ![Returns](docs/screenshots/12-returns-desktop.png) |
| About | Returns and delivery |
| ![Admin overview](docs/screenshots/13-admin-overview-desktop.png) | ![Admin products](docs/screenshots/14-admin-products-desktop.png) |
| Admin overview, full page: revenue, 14-day chart, best sellers, restock list, unread messages | Product and stock management |
| ![Admin orders](docs/screenshots/15-admin-orders-desktop.png) | ![Admin order](docs/screenshots/16-admin-order-desktop.png) |
| Every order with its status: paid, shipped and one cancelled | Order detail with status control |
| ![Admin messages](docs/screenshots/17-admin-messages-desktop.png) | |
| The message inbox, three waiting for a reply | |

### On a phone

| | | |
|---|---|---|
| ![Home on a phone](docs/screenshots/18-home-mobile.png) | ![Catalogue on a phone](docs/screenshots/19-catalogue-mobile.png) | ![Product on a phone](docs/screenshots/20-product-mobile.png) |
| Home | Catalogue | Product |

## Run it

### Docker

```bash
cp .env.example .env        # then set SECRET_KEY, ADMIN_EMAIL, ADMIN_PASSWORD
docker compose up --build
```

Open http://localhost:8000. The container creates the schema, loads the catalogue if it is
missing and creates the admin account, and keeps the database in the `kayan-data` volume. It does
not touch existing rows: a restart leaves the catalogue, the stock levels, the reviews and the
contact inbox as they are. Set `SEED_DEMO=1` in `docker-compose.yml` for a demo store with the
seeded reviews and order history.

### Local

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements-dev.txt

export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
export ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='something-long'
./venv/bin/python seed.py --demo   # schema + catalogue + demo orders + admin account
./venv/bin/python run.py           # http://127.0.0.1:8000
```

Without `ADMIN_EMAIL` and `ADMIN_PASSWORD` the seed step creates the catalogue but no admin
account, so no working credential is ever committed here. The admin password is hashed with
scrypt on the way in. To add one later:

```bash
./venv/bin/python -m flask --app app create-admin
```

`seed.py --demo` also loads the demo history: 14 customers, 16 past orders spread over the last
five weeks with mixed statuses, and 61 reviews. That is what makes the admin pages show a store
with a past rather than an empty shell.

Without `--demo` the script only creates what is missing: the schema, the catalogue and the admin
account. That is the path the container entrypoint takes on every start, so a restart cannot
delete a review, empty the contact inbox or reset a stock level. The demo path rewrites the
reviews, the inbox and the catalogue copy from `app/catalogue.py`, so run it against a demo
database, not a live one.

### Tests

```bash
./venv/bin/python -m pytest -q
```

```
70 passed in 27.02s
```

The suite runs against a temporary database per test. It covers the parts that break quietly:

- registration, duplicate emails, weak passwords, sign-in, sign-out, session rotation
- role checks: a customer gets 403 from every admin route, a stranger gets 404 for someone
  else's order
- catalogue search, category and price filters, sorting, 404s
- bag add, update, remove, quantity capped at stock
- checkout: correct totals, free shipping over $150, declined cards, bad postcodes, stock
  decremented once and the sold count raised once, an out-of-stock item refusing to sell
- the client cannot change a price: posting `price=1` still books the real price
- CSRF rejected with a missing or wrong token, on the HTML forms and the JSON API
- passwords stored as scrypt hashes, card numbers never stored
- SQL injection through the search box does not touch the table; a product name containing
  `<script>` comes back escaped
- sign-in throttling after five failures
- reviews: signed-in only, one per customer per product, score bounds enforced, the product's
  average and count update afterwards
- the contact form validating its fields and writing a row the admin inbox can read
- admin product create/edit/delete, stock updates, order status changes, audit entries

## How it is built

```
app/
  __init__.py       application factory, security headers, error handlers, CLI
  schema.sql        tables, constraints, indexes
  catalogue.py      the 25 products, reviews, demo customers and orders used by the seed
  db.py             connection per request, WAL, query helpers
  security.py       hashing, CSRF, throttling, roles, response headers
  repo.py           catalogue, review, cart, order and admin queries
  payments.py       sandbox card gateway
  store.py          storefront routes, product pages, reviews, contact, legal pages
  auth.py           register, sign in, sign out
  admin.py          back office routes
  api.py            JSON API
  money.py          cents formatting and shipping rules
  templates/        Jinja: store, auth, account, admin, errors
  static/           one stylesheet, one small script, product photographs
tests/              70 tests
scripts/            photo pipeline, screenshot capture and framing
ci/tests.yml        the same tests, ready for GitHub Actions
```

**Data model.** `users`, `categories`, `products`, `reviews`, `carts`, `cart_items`, `orders`,
`order_items`, `payments`, `contact_messages`, `login_attempts`, `audit_log`. Money is an
integer number of cents everywhere; it is formatted only when a page is rendered. Order lines
keep a copy of the product name and unit price, so a later price change never rewrites history.

**API.** Session cookie for identity, `X-CSRF-Token` header for anything that writes. Fetch a
token from `GET /api/v1/csrf` first.

| Method | Path | Notes |
|---|---|---|
| GET | `/api/v1/health` | liveness, used by the container healthcheck |
| GET | `/api/v1/products` | `q`, `category`, `min_cents`, `max_cents`, `sort`, `page`, `per_page` |
| GET | `/api/v1/products/<slug>` | one product with specs, rating and reviews |
| GET | `/api/v1/csrf` | issue a token for the current session |
| GET | `/api/v1/cart` | current cart with totals |
| POST | `/api/v1/cart` | `{product_id, quantity}` |
| POST | `/api/v1/cart/update` | `{product_id, quantity}` (0 removes) |
| POST | `/api/v1/orders` | signed-in checkout; same card rules as the HTML form |
| GET | `/api/v1/orders` | the signed-in customer's orders |

```bash
$ curl -s localhost:8000/api/v1/products?q=lamp | jq '.data[0] | {name, price_cents}'
{
  "name": "Lumen Desk Lamp",
  "price_cents": 9900
}
```

## Security decisions

This is the part I care about most, so it is spelled out rather than implied.

**Passwords.** `scrypt` through Werkzeug, with a per-password salt. The algorithm string is
stored with the hash, so the work factor can be raised later without a migration. Ten
character minimum, and a short list of obviously bad passwords is refused.

**Sessions.** The session cookie is signed, `HttpOnly`, `SameSite=Lax`, and `Secure` when
`COOKIE_SECURE=1`. The session is cleared and reissued on sign-in, so a session id captured
before login is worthless afterwards. Sign-out clears it again.

**CSRF.** A token per session, compared in constant time, required on every write: the HTML
forms carry it as a hidden field, the API as a header. It is checked in one place
(`before_request`) rather than per view, so a new route cannot forget it.

**SQL injection.** Every query is parameterised; the only string built into SQL is the
`ORDER BY`, and that comes from a fixed allow-list of four keys. There is a test that posts
`%' OR 1=1; DROP TABLE products; --` into the search box and then checks the table is intact.

**XSS.** Jinja autoescape everywhere, no `|safe` in any template, and a Content Security
Policy of `default-src 'self'` with no `unsafe-inline`. That last one is why the stylesheet and
the script are separate files and why there are no inline event handlers: the CSP would block
them. There is a test that creates a product named `<script>alert(1)</script>` and asserts the
page escapes it.

**Authorisation.** `admin_required` on every admin route, and order pages check ownership:
a customer can read only their own orders, an admin can read all, and a guest can read only
the orders placed in that browser session. Guessing an order number gets a 404.

**Money and stock.** Prices are read from the database at checkout, never from the form.
Stock is decremented with `UPDATE ... WHERE stock >= ?` inside the same transaction that
creates the order, so two shoppers cannot both buy the last unit.

**Cards.** The sandbox gateway validates the number with the Luhn checksum, the expiry and the
CVC, then stores only the brand, the last four digits and a reference. There is a test that
dumps the whole database and asserts the card number is not in it.

**Throttling.** Failed sign-ins are counted per IP in a 15-minute window; the sixth attempt
returns 429. The app trusts `X-Forwarded-For` only when `TRUST_PROXY=1`, because otherwise a
client can set its own rate-limit key.

## Design decisions worth explaining

**Server-rendered pages, not a single-page app.** Every page is HTML from the server. It loads
in one request, works without JavaScript, and there is no build step between the source and
what runs. The JavaScript in `app/static/js/app.js` is small: quantity steppers, a debounced
filter submit, card-number grouping and a delete confirmation.

**No CSS framework.** One stylesheet with custom properties for the palette and spacing. A
framework would have been faster to start and slower to make look like anything in particular.

**SQLite.** For a catalogue of this size it is the right database: a single file, real
transactions, no service to run. Every query goes through one small layer, so moving to
Postgres means changing `db.py` and the `?` placeholders, not the routes.

**Integer cents.** Floating point money produces totals that are off by a cent and
impossible to explain. Prices are integers; formatting happens at the edge.

**Reviews are a table, not a column.** A product's rating is an average over its review rows,
recomputed on read, so the product page can show the histogram and the individual reviews. The
seeded ratings are ordinary rows too: nothing about the page is a special case for demo data.

**The admin account is created from the environment.** A demo password in a public repository
becomes a real password on somebody's server. The seed step refuses to invent one.

## Photo credits

Every product photograph in `app/static/img/products/` comes from [Pexels](https://www.pexels.com)
and is used under the [Pexels License](https://www.pexels.com/license/): free for commercial and
non-commercial use, no attribution required. Each file was cropped to a square and resized;
nothing else was changed. `CREDITS.md` lists the source URL for all 25, and
`scripts/pick_photos.py` records how they were fetched and chosen.

## Limits, honestly

- Payments are simulated. No processor is contacted, no money moves, and the "declined" path
  is a rule (`4000...`) rather than a real issuer response.
- Emails described in the interface are not sent. There is no mailer.
- Shipping, delivery estimates and the returns copy are text, not carrier integrations.
- No product image upload: images are files in `app/static/img/products/`.
- The rate limiter is per IP in the database. Behind a proxy, set `TRUST_PROXY=1` and make
  sure the proxy sets the header.
- `ci/tests.yml` is deliberately outside `.github/workflows`: the token used to push this
  repository has no `workflow` scope. Copy it into place to turn the checks on.

## Regenerating the screenshots

```bash
export ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='...'
./venv/bin/python scripts/screenshots.py     # writes docs/screenshots/
```

The script needs Playwright with Chromium (`pip install playwright && playwright install
chromium`) and a server already running at `BASE_URL` (default `http://127.0.0.1:8000`). The
store should be seeded first: the admin shots read the demo orders and messages.

## Licence

MIT. See `LICENSE`. Photographs are Pexels-licensed as described above.
