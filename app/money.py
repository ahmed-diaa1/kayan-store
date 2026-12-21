"""Money is stored as integer cents and formatted for display only."""

FREE_SHIPPING_CENTS = 15000
SHIPPING_CENTS = 900


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def shipping_for(subtotal_cents: int) -> int:
    return 0 if subtotal_cents >= FREE_SHIPPING_CENTS else SHIPPING_CENTS
