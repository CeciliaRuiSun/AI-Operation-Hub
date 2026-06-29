import asyncio
from datetime import date
from decimal import Decimal

from sqlalchemy import delete

from app.db.session import AsyncSessionLocal
from app.models.supply_chain import Inventory, PurchaseOrder, Shipment, Supplier


async def seed() -> None:
    """Reset and load sample supply-chain data for local development."""

    async with AsyncSessionLocal() as session:
        # Delete child tables first so foreign-key relationships stay valid.
        for model in (Shipment, PurchaseOrder, Inventory, Supplier):
            await session.execute(delete(model))

        suppliers = [
            Supplier(name="Northstar Components", region="Midwest", reliability_score=91),
            Supplier(name="Pacific MicroWorks", region="West", reliability_score=78),
            Supplier(name="Atlas Packaging", region="South", reliability_score=84),
            Supplier(name="Harbor Industrial", region="Northeast", reliability_score=69),
        ]
        session.add_all(suppliers)
        await session.flush()

        session.add_all(
            [
                Inventory(
                    sku="SKU-AX100",
                    product_name="Assembly Controller",
                    warehouse="Dallas",
                    quantity_on_hand=42,
                    reorder_point=75,
                    unit_cost=Decimal("118.40"),
                ),
                Inventory(
                    sku="SKU-BT220",
                    product_name="Battery Module",
                    warehouse="Reno",
                    quantity_on_hand=420,
                    reorder_point=250,
                    unit_cost=Decimal("44.90"),
                ),
                Inventory(
                    sku="SKU-CP310",
                    product_name="Composite Panel",
                    warehouse="Chicago",
                    quantity_on_hand=18,
                    reorder_point=60,
                    unit_cost=Decimal("82.15"),
                ),
                Inventory(
                    sku="SKU-DK440",
                    product_name="Docking Kit",
                    warehouse="Atlanta",
                    quantity_on_hand=137,
                    reorder_point=100,
                    unit_cost=Decimal("29.75"),
                ),
            ]
        )
        session.add_all(
            [
                Shipment(
                    shipment_number="SHP-1001",
                    origin="Reno",
                    destination="Dallas",
                    carrier="FreightWave",
                    status="delayed",
                    planned_delivery_date=date(2026, 5, 14),
                    actual_delivery_date=date(2026, 5, 18),
                    delay_days=4,
                    sku="SKU-BT220",
                    quantity=180,
                ),
                Shipment(
                    shipment_number="SHP-1002",
                    origin="Chicago",
                    destination="Atlanta",
                    carrier="BlueLine Logistics",
                    status="in_transit",
                    planned_delivery_date=date(2026, 5, 22),
                    actual_delivery_date=None,
                    delay_days=2,
                    sku="SKU-CP310",
                    quantity=75,
                ),
                Shipment(
                    shipment_number="SHP-1003",
                    origin="Dallas",
                    destination="Seattle",
                    carrier="FreightWave",
                    status="delivered",
                    planned_delivery_date=date(2026, 5, 9),
                    actual_delivery_date=date(2026, 5, 9),
                    delay_days=0,
                    sku="SKU-DK440",
                    quantity=60,
                ),
                Shipment(
                    shipment_number="SHP-1004",
                    origin="Newark",
                    destination="Dallas",
                    carrier="Harbor Freight",
                    status="delayed",
                    planned_delivery_date=date(2026, 5, 17),
                    actual_delivery_date=None,
                    delay_days=6,
                    sku="SKU-AX100",
                    quantity=40,
                ),
            ]
        )
        session.add_all(
            [
                PurchaseOrder(
                    po_number="PO-9001",
                    supplier_id=suppliers[0].id,
                    sku="SKU-AX100",
                    quantity=100,
                    status="open",
                    expected_date=date(2026, 6, 10),
                ),
                PurchaseOrder(
                    po_number="PO-9002",
                    supplier_id=suppliers[1].id,
                    sku="SKU-BT220",
                    quantity=300,
                    status="received",
                    expected_date=date(2026, 5, 28),
                ),
                PurchaseOrder(
                    po_number="PO-9003",
                    supplier_id=suppliers[3].id,
                    sku="SKU-CP310",
                    quantity=125,
                    status="open",
                    expected_date=date(2026, 6, 18),
                ),
            ]
        )
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed())
