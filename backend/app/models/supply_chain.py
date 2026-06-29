from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Supplier(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Supplier reference data used by the SQL agent demo tables."""

    __tablename__ = "suppliers"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    region: Mapped[str] = mapped_column(String(80), nullable=False)
    reliability_score: Mapped[int] = mapped_column(Integer, nullable=False)

    purchase_orders = relationship("PurchaseOrder", back_populates="supplier")


class Inventory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Inventory levels by SKU and warehouse for operational questions."""

    __tablename__ = "inventory"

    sku: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    warehouse: Mapped[str] = mapped_column(String(120), nullable=False)
    quantity_on_hand: Mapped[int] = mapped_column(Integer, nullable=False)
    reorder_point: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class PurchaseOrder(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Purchase orders connected to suppliers and inventory SKUs."""

    __tablename__ = "purchase_orders"

    po_number: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    supplier_id = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    sku: Mapped[str] = mapped_column(String(80), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    expected_date: Mapped[date] = mapped_column(Date, nullable=False)

    supplier = relationship("Supplier", back_populates="purchase_orders")


class Shipment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Shipment status and delay facts used by the SQL agent."""

    __tablename__ = "shipments"

    shipment_number: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    origin: Mapped[str] = mapped_column(String(120), nullable=False)
    destination: Mapped[str] = mapped_column(String(120), nullable=False)
    carrier: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    planned_delivery_date: Mapped[date] = mapped_column(Date, nullable=False)
    actual_delivery_date: Mapped[date | None] = mapped_column(Date)
    delay_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sku: Mapped[str] = mapped_column(String(80), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
