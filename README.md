# FoodHub — Tkinter + MySQL Desktop Edition

An online food delivery desktop app: attractive gradient auth page, image-rich
menu dashboard, cart with coupons, and order history — all with colour-changing
event handlers (hover `<Enter>`/`<Leave>` + click flash on every button) and
clean Segoe UI typography.

## Files

| File | What it does |
|---|---|
| `main.py` | Entry point — creates the window, wires the four pages together |
| `auth.py` | Sign-in / sign-up page (gradient brand panel, focus glow, demo login) |
| `dashboard.py` | Menu grid with dish images + search + veg filter, and the orders page |
| `cart.py` | Cart with quantity steppers, promo coupons, bill breakdown, checkout |
| `database.py` | Data layer — MySQL when available, SQLite fallback (`foodhub.db`) |
| `schema.sql` | Optional manual MySQL setup (`mysql -u root -p < schema.sql`) |
| `images/` | burger.png, butter_chicken.png, garlic_bread.png, manchurian.png, noodles.png, paneer_tikka.png, pizza.png, schezwan_noodles.png, biryani.png, pasta.png |

## Run it

```bash
pip install -r requirements.txt   # Pillow + mysql-connector-python
python main.py
```

That's it — no MySQL needed to try the app: it falls back to a local SQLite
file automatically.

### Using MySQL

1. `mysql -u root -p < schema.sql` (creates `foodhub_db` + seed menu), or let
   the app create the tables itself.
2. Point the app at your server — either set environment variables:

   ```
   FH_MYSQL_HOST=localhost  FH_MYSQL_PORT=3306
   FH_MYSQL_USER=root       FH_MYSQL_PASSWORD=yourpassword
   FH_MYSQL_DB=foodhub_db
   ```

   or edit `MYSQL_CONFIG` at the top of `database.py`.

## Demo login

```
email:    demo@foodhub.in
password: demo1234
```

(Or click "Fill & sign in" on the auth page.)

## Notes

- Tkinter ships with Python on Windows/macOS; on Linux: `sudo apt install python3-tk`.
- Pillow is used to crop/resize the dish images; without it the app still runs
  with emoji placeholders.
- Every button flashes a colour on click (`activebackground`) and shifts on
  hover (bound `<Enter>`/`<Leave>` handlers); the auth fields glow orange on
  focus — the "colour changing on click/focus" requirement.

A matching web edition of this app is running on the Emergent preview URL.
