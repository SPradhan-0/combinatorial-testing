"""Small checkout shipping artifact used for the combinatorial testing lab."""


REGION_BASE_RATE = {
    "domestic": 7,
    "alaska_hawaii": 14,
    "international": 28,
}

SPEED_SURCHARGE = {
    "standard": 0,
    "express": 8,
    "overnight": 22,
    "pickup": 0,
}

CART_TOTAL = {
    "low": 35,
    "free_ship_threshold": 75,
    "high": 200,
}


def validate_order(order):
    """Return a list of domain-rule violations for an order dictionary."""
    errors = []

    if order["shipping_speed"] == "pickup" and order["destination"] != "domestic":
        errors.append("pickup is only available for domestic orders")

    if order["shipping_speed"] == "overnight" and order["destination"] == "international":
        errors.append("overnight is not available for international orders")

    if order["hazmat"] == "yes" and order["destination"] == "international":
        errors.append("hazmat orders cannot ship internationally")

    if order["hazmat"] == "yes" and order["shipping_speed"] == "overnight":
        errors.append("hazmat orders cannot use overnight shipping")

    if order["payment"] == "invoice" and order["customer"] == "guest":
        errors.append("guest customers cannot pay by invoice")

    if order["payment"] == "gift_card" and order["cart_total"] == "high":
        errors.append("gift cards cannot be used for high-value orders")

    if order["promo"] == "free_shipping" and order["cart_total"] == "low":
        errors.append("free shipping promo requires the threshold cart total")

    if order["promo"] == "employee_discount" and order["customer"] != "employee":
        errors.append("employee discount is only for employee accounts")

    if order["customer"] == "employee" and order["promo"] == "international_saver":
        errors.append("employee discount policy excludes international saver")

    if order["promo"] == "international_saver" and order["destination"] != "international":
        errors.append("international saver applies only to international shipping")

    if order["shipping_speed"] == "pickup" and order["gift_wrap"] == "yes":
        errors.append("pickup orders cannot be gift wrapped")

    return errors


def quote_order(order):
    """Calculate a shipping quote or raise ValueError for invalid orders."""
    errors = validate_order(order)
    if errors:
        raise ValueError("; ".join(errors))

    if order["shipping_speed"] == "pickup":
        shipping = 0
    else:
        shipping = REGION_BASE_RATE[order["destination"]]
        shipping += SPEED_SURCHARGE[order["shipping_speed"]]

    if order["promo"] == "free_shipping":
        shipping = 0
    elif order["promo"] == "international_saver":
        shipping = max(0, shipping - 10)

    if order["gift_wrap"] == "yes":
        shipping += 5

    cart_total = CART_TOTAL[order["cart_total"]]
    total = cart_total + shipping

    if order["promo"] == "employee_discount":
        total = round(total * 0.85, 2)

    return {
        "cart_total": cart_total,
        "shipping": shipping,
        "total": total,
        "manual_review": order["payment"] == "invoice" or order["hazmat"] == "yes",
    }
