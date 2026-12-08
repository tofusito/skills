---
name: deal-watch
description: Check stores for campaigns, promotions and price drops on items the user is watching, and report only confirmed deals with the real final price. Use when the user asks if something is on sale, to watch a price, to check a sales event such as Black Friday or Prime Day, or for scheduled deal-checking routines.
---

# Deal watch

## Keep a watch list

For each item: exact model, store, product URL, normal price, target price, date added. Keep it in a file or
table the routine reads every run.

## Each check

1. **Campaigns**: the store's campaign page, home page and promotions page. Note the campaign name and its dates.
2. **Watched items**: open each product page. Read the price the cart would charge: with the discount applied,
   plus shipping, minus coupons that apply automatically. Ignore "was" prices; compare with the normal price in
   the watch list.
3. **Confirm**: a deal counts only if the price is visible on the product page now and the item is in stock.
   Banners, emails and "coming soon" pages are unconfirmed.

## Report

```
✅ Confirmed: Monitor X27 at Store A, 249 EUR (normal 329, target 260), ends Sunday
❔ Unconfirmed: Store B banner announces 20% off monitors from Friday
```

Only report changes since the last check. Nothing new: send nothing.

## Never

Add to cart, buy, sign up for newsletters or accept cookies beyond what reading the page needs.
