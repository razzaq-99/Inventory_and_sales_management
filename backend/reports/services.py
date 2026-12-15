from sqlalchemy.orm import joinedload

from ..products.models import Product
from ..sales.models import Sale


def _quantity_sold(item) -> int:
    return item[1]["quantity"]


def _revenue_earned(item) -> float:
    return item[1]["revenue"]


def dashboard(db, user_id: int) -> dict:
    sales = db.query(Sale).filter(Sale.user_id == user_id).all()
    products = (
        db.query(Product)
        .options(joinedload(Product.category))
        .filter(Product.user_id == user_id)
        .all()
    )
    products_by_id = {product.id: product for product in products}

    revenue = round(sum(s.total for s in sales), 2)
    profit = round(sum((s.unit_price - s.cost_price) * s.quantity for s in sales), 2)
    low_stock = sum(product.quantity <= product.reorder_level for product in products)
    stock_health = (
        round((len(products) - low_stock) / len(products) * 100, 1) if products else 0
    )

    over_time = {}
    top = {}
    categories = {}
    inventory_values = {
        "In stock": 0.0,
        "Low stock": 0.0,
        "Out of stock": 0.0,
    }

    for sale in sales:
        day = sale.created_at.strftime("%Y-%m-%d")
        day_totals = over_time.setdefault(day, {"revenue": 0.0, "units_sold": 0})
        day_totals["revenue"] += sale.total
        day_totals["units_sold"] += sale.quantity

        product_totals = top.setdefault(
            sale.product_id, {"quantity": 0, "revenue": 0.0}
        )
        product_totals["quantity"] += sale.quantity
        product_totals["revenue"] += sale.total

        product = products_by_id.get(sale.product_id)
        category_name = (
            product.category.name if product and product.category else "Unknown"
        )
        category_totals = categories.setdefault(
            category_name,
            {"quantity": 0, "revenue": 0.0},
        )
        category_totals["quantity"] += sale.quantity
        category_totals["revenue"] += sale.total

    for product in products:
        if product.quantity == 0:
            status = "Out of stock"
        elif product.quantity <= product.reorder_level:
            status = "Low stock"
        else:
            status = "In stock"
        inventory_values[status] += product.quantity * product.cost_price

    return {
        "revenue": revenue,
        "profit": profit,
        "sales_count": len(sales),
        "low_stock_count": low_stock,
        "stock_health_percent": stock_health,
        "sales_over_time": [
            {
                "date": day,
                "revenue": round(values["revenue"], 2),
                "units_sold": values["units_sold"],
            }
            for day, values in sorted(over_time.items())
        ],
        "top_products": [
            {
                "product_id": product_id,
                "name": (
                    products_by_id[product_id].name
                    if product_id in products_by_id
                    else "Unknown"
                ),
                "quantity_sold": values["quantity"],
                "revenue": round(values["revenue"], 2),
            }
            for product_id, values in sorted(
                top.items(), key=_quantity_sold, reverse=True
            )
        ],
        "top_categories": [
            {
                "name": name,
                "units_sold": values["quantity"],
                "revenue": round(values["revenue"], 2),
            }
            for name, values in sorted(
                categories.items(),
                key=_revenue_earned,
                reverse=True,
            )
        ],
        "inventory_valuation": [
            {"status": status, "value": round(value, 2)}
            for status, value in inventory_values.items()
        ],
    }
