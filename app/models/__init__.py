"""SQLAlchemy ORM models for the chuyan_crm database.

Each model maps 1:1 to a table. Field names match the database column
names exactly (every field name in this schema is unique).
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy import (
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..dependencies.database import Base
from .refresh_token import RefreshToken  # noqa: E402


class Category(Base):
    __tablename__ = "category"

    category_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    category_name: Mapped[str] = mapped_column(String(80), nullable=False)
    category_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    category_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    category_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    products: Mapped[list["Product"]] = relationship(back_populates="category")


class Client(Base):
    __tablename__ = "client"

    client_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    client_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.user_id"), nullable=False
    )
    client_firstname: Mapped[str] = mapped_column(String(80), nullable=False)
    client_lastname: Mapped[str] = mapped_column(String(80), nullable=False)
    client_gender: Mapped[str] = mapped_column(Enum("M", "F"), nullable=False)
    client_jobtitle: Mapped[str] = mapped_column(String(30), nullable=False)
    client_phone: Mapped[str] = mapped_column(String(30), nullable=False)
    client_fax: Mapped[str] = mapped_column(String(30), nullable=False)
    client_email: Mapped[str] = mapped_column(String(300), nullable=False)
    client_whatsapp: Mapped[str] = mapped_column(String(30), nullable=False)
    client_wechat: Mapped[str] = mapped_column(String(30), nullable=False)
    client_qq: Mapped[str] = mapped_column(String(30), nullable=False)
    client_companyname: Mapped[str] = mapped_column(String(80), nullable=False)
    client_companydescription: Mapped[str] = mapped_column(Text, nullable=False)
    client_companyaddress: Mapped[str] = mapped_column(String(300), nullable=False)
    client_companyphone: Mapped[str] = mapped_column(String(30), nullable=False)
    client_companyfax: Mapped[str] = mapped_column(String(30), nullable=False)
    client_companyemail: Mapped[str] = mapped_column(String(300), nullable=False)
    client_companywebsite: Mapped[str] = mapped_column(String(300), nullable=False)
    client_companyremark: Mapped[str] = mapped_column(Text, nullable=False)
    client_from: Mapped[str] = mapped_column(String(30), nullable=False)
    client_deletereason: Mapped[str] = mapped_column(String(300), nullable=False, default="")
    client_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    client_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    client_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    user: Mapped["User"] = relationship(back_populates="clients")
    followups: Mapped[list["Followup"]] = relationship(back_populates="client")
    quotations: Mapped[list["Quotation"]] = relationship(back_populates="client")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="client")


class Followup(Base):
    __tablename__ = "followup"

    followup_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    followup_client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.client_id"), nullable=False
    )
    followup_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.user_id"), nullable=False
    )
    followup_recall: Mapped[DateTime] = mapped_column(DateTime, nullable=False)
    followup_remark: Mapped[str] = mapped_column(Text, nullable=False)
    followup_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )

    client: Mapped["Client"] = relationship(back_populates="followups")
    user: Mapped["User"] = relationship(back_populates="followups")


class Invoice(Base):
    __tablename__ = "invoice"

    invoice_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    invoice_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.user_id"), nullable=False
    )
    invoice_client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.client_id"), nullable=False
    )
    invoice_language: Mapped[str] = mapped_column(
        Enum("en", "tc", "sc"), nullable=False, server_default="en"
    )
    invoice_currency: Mapped[str] = mapped_column(
        Enum("rmb", "hkd", "aud", "usd"), nullable=False
    )
    invoice_chop: Mapped[str] = mapped_column(
        Enum("china", "hongkong"), nullable=False, server_default="china"
    )
    invoice_hourlyrate: Mapped[int] = mapped_column(Integer, nullable=False)
    invoice_number: Mapped[str] = mapped_column(String(30), nullable=False)
    invoice_quotationnumber: Mapped[str] = mapped_column(String(30), nullable=False)
    invoice_serial: Mapped[int] = mapped_column(Integer, nullable=False)
    invoice_usercompanyname: Mapped[str] = mapped_column(String(80), nullable=False)
    invoice_usercompanyaddress: Mapped[str] = mapped_column(
        String(300), nullable=False
    )
    invoice_usercompanyphone: Mapped[str] = mapped_column(String(30), nullable=False)
    invoice_username: Mapped[str] = mapped_column(String(80), nullable=False)
    invoice_userphone: Mapped[str] = mapped_column(String(30), nullable=False)
    invoice_userfax: Mapped[str] = mapped_column(String(30), nullable=False)
    invoice_useremail: Mapped[str] = mapped_column(String(80), nullable=False)
    invoice_clientcompanyname: Mapped[str] = mapped_column(
        String(80), nullable=False
    )
    invoice_clientcompanyaddress: Mapped[str] = mapped_column(
        String(300), nullable=False
    )
    invoice_clientname: Mapped[str] = mapped_column(String(80), nullable=False)
    invoice_clientphone: Mapped[str] = mapped_column(String(30), nullable=False)
    invoice_clientfax: Mapped[str] = mapped_column(String(30), nullable=False)
    invoice_clientemail: Mapped[str] = mapped_column(String(80), nullable=False)
    invoice_total: Mapped[int] = mapped_column(Integer, nullable=False)
    invoice_paid: Mapped[int] = mapped_column(Integer, nullable=False)
    invoice_pay: Mapped[int] = mapped_column(Integer, nullable=False)
    invoice_balance: Mapped[int] = mapped_column(Integer, nullable=False)
    invoice_payment: Mapped[str] = mapped_column(Text, nullable=False)
    invoice_completed: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )
    invoice_accountremark: Mapped[str] = mapped_column(String(80), nullable=False)
    invoice_deletereason: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    invoice_issue: Mapped[Date] = mapped_column(Date, nullable=False)
    invoice_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    invoice_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    invoice_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    user: Mapped["User"] = relationship(back_populates="invoices")
    client: Mapped["Client"] = relationship(back_populates="invoices")
    items: Mapped[list["InvoiceItem"]] = relationship(
        back_populates="invoice", cascade="all, delete-orphan", lazy="selectin"
    )


class InvoiceItem(Base):
    __tablename__ = "invoiceitem"

    invoiceitem_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    invoiceitem_invoice_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("invoice.invoice_id"), nullable=False
    )
    invoiceitem_product_id: Mapped[int] = mapped_column(Integer, nullable=False)
    invoiceitem_producttypename: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    invoiceitem_productcode: Mapped[str] = mapped_column(String(30), nullable=False)
    invoiceitem_productname: Mapped[str] = mapped_column(String(80), nullable=False)
    invoiceitem_productdetail: Mapped[str] = mapped_column(Text, nullable=False)
    invoiceitem_productprice: Mapped[int] = mapped_column(Integer, nullable=False)
    invoiceitem_producthour: Mapped[int] = mapped_column(Integer, nullable=False)
    invoiceitem_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    invoiceitem_subtotal: Mapped[int] = mapped_column(Integer, nullable=False)

    invoice: Mapped["Invoice"] = relationship(back_populates="items")


class Log(Base):
    __tablename__ = "log"

    log_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    log_user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    log_ip: Mapped[str] = mapped_column(String(30), nullable=False)
    log_path: Mapped[str] = mapped_column(String(300), nullable=False)
    log_permissionclass: Mapped[str] = mapped_column(String(30), nullable=False)
    log_permissionaction: Mapped[str] = mapped_column(String(30), nullable=False)
    log_recordid: Mapped[int] = mapped_column(Integer, nullable=False)
    log_sql: Mapped[str] = mapped_column(Text, nullable=False)
    log_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )


class Permission(Base):
    __tablename__ = "permission"

    permission_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    permission_class: Mapped[str] = mapped_column(String(80), nullable=False)
    permission_action: Mapped[str] = mapped_column(String(80), nullable=False)
    permission_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    permission_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    permission_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    roles: Mapped[list["Role"]] = relationship(
        secondary="z_permission_role", back_populates="permissions"
    )


class Product(Base):
    __tablename__ = "product"

    product_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    product_category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("category.category_id"), nullable=False
    )
    product_vendor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("vendor.vendor_id"), nullable=False
    )
    product_type_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("type.type_id"), nullable=False
    )
    product_code: Mapped[str] = mapped_column(String(30), nullable=False)
    product_nameen: Mapped[str] = mapped_column(String(80), nullable=False)
    product_nametc: Mapped[str] = mapped_column(String(80), nullable=False)
    product_namesc: Mapped[str] = mapped_column(String(80), nullable=False)
    product_detailen: Mapped[str] = mapped_column(Text, nullable=False)
    product_detailtc: Mapped[str] = mapped_column(Text, nullable=False)
    product_detailsc: Mapped[str] = mapped_column(Text, nullable=False)
    product_hour: Mapped[int] = mapped_column(Integer, nullable=False)
    product_pricermb: Mapped[int] = mapped_column(Integer, nullable=False)
    product_pricehkd: Mapped[int] = mapped_column(Integer, nullable=False)
    product_priceusd: Mapped[int] = mapped_column(Integer, nullable=False)
    product_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    product_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    product_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    category: Mapped["Category"] = relationship(back_populates="products")
    vendor: Mapped["Vendor"] = relationship(back_populates="products")
    type: Mapped["Type"] = relationship(back_populates="products")


class Quotation(Base):
    __tablename__ = "quotation"

    quotation_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    quotation_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.user_id"), nullable=False
    )
    quotation_client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.client_id"), nullable=False
    )
    quotation_language: Mapped[str] = mapped_column(
        Enum("tc", "sc", "en"), nullable=False, server_default="en"
    )
    quotation_currency: Mapped[str] = mapped_column(
        Enum("hkd", "rmb", "usd"), nullable=False
    )
    quotation_hourlyrate: Mapped[int] = mapped_column(Integer, nullable=False)
    quotation_number: Mapped[str] = mapped_column(String(30), nullable=False)
    quotation_serial: Mapped[int] = mapped_column(Integer, nullable=False)
    quotation_version: Mapped[int] = mapped_column(Integer, nullable=False)
    quotation_usercompanyname: Mapped[str] = mapped_column(
        String(80), nullable=False
    )
    quotation_usercompanyaddress: Mapped[str] = mapped_column(
        String(300), nullable=False
    )
    quotation_usercompanyphone: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    quotation_username: Mapped[str] = mapped_column(String(80), nullable=False)
    quotation_userphone: Mapped[str] = mapped_column(String(30), nullable=False)
    quotation_userfax: Mapped[str] = mapped_column(String(30), nullable=False)
    quotation_useremail: Mapped[str] = mapped_column(String(80), nullable=False)
    quotation_clientcompanyname: Mapped[str] = mapped_column(
        String(80), nullable=False
    )
    quotation_clientcompanyaddress: Mapped[str] = mapped_column(
        String(300), nullable=False
    )
    quotation_clientname: Mapped[str] = mapped_column(String(80), nullable=False)
    quotation_clientphone: Mapped[str] = mapped_column(String(30), nullable=False)
    quotation_clientfax: Mapped[str] = mapped_column(String(30), nullable=False)
    quotation_clientemail: Mapped[str] = mapped_column(String(80), nullable=False)
    quotation_total: Mapped[int] = mapped_column(Integer, nullable=False)
    quotation_remark: Mapped[str] = mapped_column(Text, nullable=False)
    quotation_warranty: Mapped[str] = mapped_column(Text, nullable=False)
    quotation_delivery: Mapped[str] = mapped_column(Text, nullable=False)
    quotation_payment: Mapped[str] = mapped_column(Text, nullable=False)
    quotation_confirmed: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )
    quotation_deletereason: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    quotation_issue: Mapped[Date] = mapped_column(Date, nullable=False)
    quotation_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    quotation_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    quotation_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    user: Mapped["User"] = relationship(back_populates="quotations")
    client: Mapped["Client"] = relationship(back_populates="quotations")
    items: Mapped[list["QuotationItem"]] = relationship(
        back_populates="quotation", cascade="all, delete-orphan", lazy="selectin"
    )


class QuotationItem(Base):
    __tablename__ = "quotationitem"

    quotationitem_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    quotationitem_quotation_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("quotation.quotation_id"), nullable=False
    )
    quotationitem_product_id: Mapped[int] = mapped_column(Integer, nullable=False)
    quotationitem_producttypename: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    quotationitem_productcode: Mapped[str] = mapped_column(String(30), nullable=False)
    quotationitem_productname: Mapped[str] = mapped_column(String(80), nullable=False)
    quotationitem_productdetail: Mapped[str] = mapped_column(Text, nullable=False)
    quotationitem_productprice: Mapped[int] = mapped_column(Integer, nullable=False)
    quotationitem_producthour: Mapped[int] = mapped_column(Integer, nullable=False)
    quotationitem_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    quotationitem_subtotal: Mapped[int] = mapped_column(Integer, nullable=False)

    quotation: Mapped["Quotation"] = relationship(back_populates="items")


class Role(Base):
    __tablename__ = "role"

    role_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    role_name: Mapped[str] = mapped_column(String(80), nullable=False)
    role_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    role_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    role_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    permissions: Mapped[list["Permission"]] = relationship(
        secondary="z_permission_role", back_populates="roles"
    )
    users: Mapped[list["User"]] = relationship(
        secondary="z_role_user", back_populates="roles"
    )


class Setting(Base):
    __tablename__ = "setting"

    setting_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    setting_name: Mapped[str] = mapped_column(String(80), nullable=False)
    setting_value: Mapped[str] = mapped_column(String(80), nullable=False)
    setting_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )


class Type(Base):
    __tablename__ = "type"

    type_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    type_name: Mapped[str] = mapped_column(String(30), nullable=False)
    type_deletereason: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    type_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    type_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    type_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    products: Mapped[list["Product"]] = relationship(back_populates="type")


class User(Base):
    __tablename__ = "user"

    user_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    user_name: Mapped[str] = mapped_column(String(80), nullable=False)
    user_username: Mapped[str] = mapped_column(String(80), nullable=False)
    user_password: Mapped[str] = mapped_column(String(80), nullable=False)
    user_password_hash: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    user_phone: Mapped[str] = mapped_column(String(30), nullable=False)
    user_fax: Mapped[str] = mapped_column(String(30), nullable=False)
    user_email: Mapped[str] = mapped_column(String(300), nullable=False)
    user_login: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )
    user_deletereason: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    user_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    user_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    user_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    clients: Mapped[list["Client"]] = relationship(back_populates="user")
    followups: Mapped[list["Followup"]] = relationship(back_populates="user")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="user")
    quotations: Mapped[list["Quotation"]] = relationship(back_populates="user")
    roles: Mapped[list["Role"]] = relationship(
        secondary="z_role_user", back_populates="users"
    )


class Vendor(Base):
    __tablename__ = "vendor"

    vendor_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    vendor_name: Mapped[str] = mapped_column(String(30), nullable=False)
    vendor_deletereason: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    vendor_create: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    vendor_modify: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    vendor_deleted: Mapped[str] = mapped_column(
        Enum("Y", "N"), nullable=False, server_default="N"
    )

    products: Mapped[list["Product"]] = relationship(back_populates="vendor")


from .junction import z_permission_role, z_role_user  # noqa: E402,F401
