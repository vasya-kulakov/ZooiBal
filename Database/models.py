from typing import Optional
import datetime
import decimal
import enum
from sqlalchemy import MetaData, BigInteger, Boolean, CheckConstraint, Column, Date, DateTime, Enum, ForeignKeyConstraint, Identity, Index, Integer, Numeric, PrimaryKeyConstraint, String, Table, Text, UniqueConstraint, VARCHAR, text
from sqlalchemy.dialects.postgresql import DOMAIN
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    metadata = MetaData()


class CatalogItemType(str, enum.Enum):
    PRODUCT = 'product'
    SERVICE = 'service'


class DepartmentType(str, enum.Enum):
    ANIMAL = 'animal'
    SERVICE = 'service'
    TECHNICAL = 'technical'


class DiscountType(str, enum.Enum):
    BIRTHDAY = 'birthday'
    GROUP_VISIT = 'group_visit'
    RECEIPT_THRESHOLD = 'receipt_threshold'


class PaymentStatus(str, enum.Enum):
    PAID = 'paid'
    UNPAID = 'unpaid'


class RefundStatus(str, enum.Enum):
    REQUESTED = 'requested'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    COMPLETED = 'completed'


class Sex(str, enum.Enum):
    МУЖСКОЙ = 'мужской'
    ЖЕНСКИЙ = 'женский'


class Building(Base):
    __tablename__ = 'building'
    __table_args__ = (
        PrimaryKeyConstraint('building_id', name='building_pkey'),
        {'comment': 'Здания, расположенные в зоопарке'}
    )

    building_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[Optional[str]] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text)

    department: Mapped[list['Department']] = relationship('Department', back_populates='building')


class CatalogItem(Base):
    __tablename__ = 'catalog_item'
    __table_args__ = (
        PrimaryKeyConstraint('catalog_item_id', name='catalog_item_pkey'),
        {'comment': 'Общий каталог товаров и услуг зоопарка'}
    )

    catalog_item_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    item_type: Mapped[CatalogItemType] = mapped_column(Enum(CatalogItemType, values_callable=lambda cls: [member.value for member in cls], name='catalog_item_type'), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))

    establishment_catalog_item: Mapped[list['EstablishmentCatalogItem']] = relationship('EstablishmentCatalogItem', back_populates='catalog_item')
    service_receipt_item: Mapped[list['ServiceReceiptItem']] = relationship('ServiceReceiptItem', back_populates='catalog_item')


class Employee(Base):
    __tablename__ = 'employee'
    __table_args__ = (
        CheckConstraint('salary >= 0::numeric', name='employee_salary_check'),
        PrimaryKeyConstraint('employee_id', name='employee_pkey'),
        UniqueConstraint('phone', name='employee_phone_key'),
        {'comment': 'Сведения о сотруднике'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    hire_date: Mapped[datetime.date] = mapped_column(Date, nullable=False, server_default=text('CURRENT_DATE'))
    salary: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    middle_name: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[Optional[str]] = mapped_column(String(30))
    email: Mapped[Optional[str]] = mapped_column(String(255))

    department: Mapped[list['Department']] = relationship('Department', secondary='department_chief', back_populates='employee')
    department_employee: Mapped[list['DepartmentEmployee']] = relationship('DepartmentEmployee', back_populates='employee')


class ServiceEstablishment(Base):
    __tablename__ = 'service_establishment'
    __table_args__ = (
        PrimaryKeyConstraint('establishment_id', name='service_establishment_pkey'),
        UniqueConstraint('department_id', name='service_establishment_department_id_key'),
        {'comment': 'Сервисные заведения, расположенные на территории зоопарка'}
    )

    establishment_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    department_id: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    address: Mapped[Optional[str]] = mapped_column(String(255))
    phone: Mapped[Optional[str]] = mapped_column(String(30))

    accrual: Mapped[list['Accrual']] = relationship('Accrual', back_populates='establishment')
    establishment_catalog_item: Mapped[list['EstablishmentCatalogItem']] = relationship('EstablishmentCatalogItem', back_populates='establishment')
    service_receipt: Mapped[list['ServiceReceipt']] = relationship('ServiceReceipt', back_populates='establishment')


class Species(Base):
    __tablename__ = 'species'
    __table_args__ = (
        PrimaryKeyConstraint('species_id', name='species_pkey'),
        {'comment': 'Вид животного'}
    )

    species_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    latin_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    animal: Mapped[list['Animal']] = relationship('Animal', back_populates='species')


class Tariff(Base):
    __tablename__ = 'tariff'
    __table_args__ = (
        PrimaryKeyConstraint('tariff_id', name='tariff_pkey'),
        {'comment': 'Тарифы посещения зоопарка в зависимости от продолжительности '
                'сеанса'}
    )

    tariff_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    min_duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    max_duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    zoo_receipt: Mapped[list['ZooReceipt']] = relationship('ZooReceipt', back_populates='tariff')



t_v_department_employees = Table(
    'v_department_employees', Base.metadata,
    Column('department_id', Integer),
    Column('name', String(150)),
    Column('department_type', Enum(DepartmentType, values_callable=lambda cls: [member.value for member in cls], name='department_type')),
    Column('assigned_from', Date),
    Column('employee_id', Integer),
    Column('first_name', String(100)),
    Column('last_name', String(100)),
    Column('middle_name', String(100)),
    Column('phone', String(30)),
    Column('email', String(255)),
    Column('hire_date', Date),
)

t_v_accrual_remittances = Table(
    'v_accrual_remittances', Base.metadata,
    Column('accrual_id', Integer),
    Column('establishment_id', Integer),
    Column('establishment_name', String(100)),
    Column('period_start', Date),
    Column('period_end', Date),
    Column('accrued_at', DateTime),
    Column('revenue_amount', Numeric(12, 2)),
    Column('accrual_amount', Numeric(12, 2)),
    Column('remittance_count', BigInteger),
    Column('remitted_amount', Numeric),
    Column('outstanding_amount', Numeric)
)


t_v_animal_feeding_history = Table(
    'v_animal_feeding_history', Base.metadata,
    Column('feeding_record_id', Integer),
    Column('animal_id', Integer),
    Column('animal_name', String(100)),
    Column('species_name', String(100)),
    Column('feeding_time', DateTime),
    Column('food_description', String(255)),
    Column('quantity_kg', Numeric(10, 3)),
    Column('employee_id', Integer),
    Column('keeper_name', Text)
)


t_v_animal_medical_history = Table(
    'v_animal_medical_history', Base.metadata,
    Column('medical_record_id', Integer),
    Column('animal_id', Integer),
    Column('animal_name', String(100)),
    Column('species_name', String(100)),
    Column('examination_date', DateTime),
    Column('diagnosis', Text),
    Column('treatment', Text),
    Column('notes', Text),
    Column('veterinarian_id', Integer),
    Column('veterinarian_name', Text)
)


t_v_animal_overview = Table(
    'v_animal_overview', Base.metadata,
    Column('animal_id', Integer),
    Column('animal_name', String(100)),
    Column('species_id', Integer),
    Column('species_name', String(100)),
    Column('latin_name', String(100)),
    Column('sex', Enum(Sex, values_callable=lambda cls: [member.value for member in cls], name='sex')),
    Column('birth_date', Date),
    Column('arrival_date', Date),
    Column('departure_date', Date),
    Column('department_id', Integer),
    Column('department_name', String(150)),
    Column('building_name', String(150))
)


t_v_department_popularity = Table(
    'v_department_popularity', Base.metadata,
    Column('department_id', Integer),
    Column('department_name', String(150)),
    Column('department_type', Enum(DepartmentType, values_callable=lambda cls: [member.value for member in cls], name='department_type')),
    Column('building_name', String(150)),
    Column('visit_count', BigInteger),
    Column('unique_session_count', BigInteger),
    Column('total_duration_minutes', BigInteger)
)


t_v_department_visits = Table(
    'v_department_visits', Base.metadata,
    Column('department_visit_id', Integer),
    Column('session_id', Integer),
    Column('party_id', DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData())),
    Column('party_type', Text),
    Column('visitor_name', String(100)),
    Column('group_name', String(150)),
    Column('department_id', Integer),
    Column('department_name', String(150)),
    Column('department_type', Enum(DepartmentType, values_callable=lambda cls: [member.value for member in cls], name='department_type')),
    Column('building_id', Integer),
    Column('building_name', String(150)),
    Column('entered_at', DateTime),
    Column('exited_at', DateTime),
    Column('duration_minutes', Integer)
)

t_v_catalog_itemservice = Table(
    'v_catalog_itemservice', Base.metadata,
    Column('catalog_item_id', Integer),
    Column('item_type', Enum(CatalogItemType, values_callable=lambda cls: [member.value for member in cls], name='catalog_item_type')),
    Column('name', String(150)),
    Column('description', Text),
    Column('duration_minutes', Integer),
    Column('is_active', Boolean)
)
t_v_establishment_catalog = Table(
    'v_establishment_catalog', Base.metadata,
    Column('establishment_id', Integer),
    Column('establishment_name', String(100)),
    Column('establishment_address', String(255)),
    Column('phone', String(30)),
    Column('establishment_is_active', Boolean),
    Column('department_id', Integer),
    Column('department_name', String(150)),
    Column('building_name', String(150)),
    Column('catalog_item_id', Integer),
    Column('item_name', String(150)),
    Column('item_type', Enum(CatalogItemType, values_callable=lambda cls: [member.value for member in cls], name='catalog_item_type')),
    Column('item_is_active', Boolean),
    Column('unit_price', Numeric(12, 2)),
    Column('is_available', Boolean),
    Column('product_description', Text),
    Column('service_description', Text),
    Column('duration_minutes', Integer)
)


t_v_establishment_finances = Table(
    'v_establishment_finances', Base.metadata,
    Column('establishment_id', Integer),
    Column('establishment_name', String(100)),
    Column('paid_receipt_count', BigInteger),
    Column('paid_revenue', Numeric),
    Column('completed_refund_count', BigInteger),
    Column('refunded_amount', Numeric),
    Column('net_revenue', Numeric)
)


t_v_service_receipt_details = Table(
    'v_service_receipt_details', Base.metadata,
    Column('service_receipt_id', Integer),
    Column('establishment_id', Integer),
    Column('establishment_name', String(100)),
    Column('visit_session_id', Integer),
    Column('issued_at', DateTime),
    Column('payment_status', Enum(PaymentStatus, values_callable=lambda cls: [member.value for member in cls], name='payment_status')),
    Column('paid_at', DateTime),
    Column('receipt_total_amount', Numeric(12, 2)),
    Column('line_number', Integer),
    Column('catalog_item_id', Integer),
    Column('item_name', String(150)),
    Column('item_type', Enum(CatalogItemType, values_callable=lambda cls: [member.value for member in cls], name='catalog_item_type')),
    Column('quantity', Numeric(10, 3)),
    Column('unit_price', Numeric(12, 2)),
    Column('line_total', Numeric(12, 2))
)


t_v_visit_group_members = Table(
    'v_visit_group_members', Base.metadata,
    Column('group_party_id', DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData())),
    Column('group_name', String(150)),
    Column('visitor_party_id', DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData())),
    Column('visitor_name', String(100)),
    Column('birth_date', Date)
)


t_employee_specialization = Table(
    'v_employee_specialization', Base.metadata,
    Column('employee_id', Integer),
    Column('first_name', String(100)),
    Column('last_name', String(100)),
    Column('middle_name', String(100)),
    Column('phone', String(30)),
    Column('email', String(255)),
    Column('hire_date', Date),
    Column('salary', Numeric(12, 2)),
    Column('is_active', Boolean),
    Column('specialization', Text)
)


t_v_visit_sessions = Table(
    'v_visit_sessions', Base.metadata,
    Column('session_id', Integer),
    Column('party_id', DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData())),
    Column('party_type', Text),
    Column('visitor_name', String(100)),
    Column('group_name', String(150)),
    Column('started_at', DateTime),
    Column('ended_at', DateTime),
    Column('duration_minutes', Integer)
)


t_v_zoo_receipt_details = Table(
    'v_zoo_receipt_details', Base.metadata,
    Column('zoo_receipt_id', Integer),
    Column('session_id', Integer),
    Column('party_id', DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData())),
    Column('party_type', Text),
    Column('visitor_name', String(100)),
    Column('group_name', String(150)),
    Column('started_at', DateTime),
    Column('ended_at', DateTime),
    Column('issued_at', DateTime),
    Column('duration_minutes', Integer),
    Column('tariff_id', Integer),
    Column('tariff_name', String(150)),
    Column('tariff_amount', Numeric(12, 2)),
    Column('service_amount', Numeric(12, 2)),
    Column('discount_amount', Numeric(12, 2)),
    Column('total_amount', Numeric(12, 2)),
    Column('payment_status', Enum(PaymentStatus, values_callable=lambda cls: [member.value for member in cls], name='payment_status')),
    Column('included_service_receipt_count', BigInteger),
    Column('included_service_receipt_ids', Text),
    Column('applied_discounts', Text)
)


class VisitGroup(Base):
    __tablename__ = 'visit_group'
    __table_args__ = (
        PrimaryKeyConstraint('party_id', name='visit_group_pkey'),
    )

    party_id: Mapped[str] = mapped_column(DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData()), primary_key=True)
    group_name: Mapped[Optional[str]] = mapped_column(String(150))

    visitor_party: Mapped[list['Visitor']] = relationship('Visitor', secondary='group_member', back_populates='group_party')


class VisitSession(Base):
    __tablename__ = 'visit_session'
    __table_args__ = (
        PrimaryKeyConstraint('session_id', name='visit_session_pkey'),
        {'comment': 'Сеансы посещения зоопарка индивидуальными и групповыми '
                'посетителями'}
    )

    session_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    party_id: Mapped[str] = mapped_column(DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData()), nullable=False)
    started_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    ended_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer)

    service_receipt: Mapped[list['ServiceReceipt']] = relationship('ServiceReceipt', back_populates='visit_session')
    zoo_receipt: Mapped['ZooReceipt'] = relationship('ZooReceipt', uselist=False, back_populates='session')
    department_visit: Mapped[list['DepartmentVisit']] = relationship('DepartmentVisit', back_populates='session')


class Visitor(Base):
    __tablename__ = 'visitor'
    __table_args__ = (
        PrimaryKeyConstraint('party_id', name='visitor_pkey'),
        UniqueConstraint('phone', name='visitor_phone_key'),
        {'comment': 'Таблица посетителей'}
    )

    party_id: Mapped[str] = mapped_column(DOMAIN('party_id_domain', VARCHAR(collation='default'), constraint_name='party_id_domain_check', not_null=False, check=text("VALUE::text ~ '^(ЛП|ГП)-[0-9]{8}$'::text"), create_type=False, schema=None, metadata=MetaData()), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    birth_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    phone: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(100))

    group_party: Mapped[list['VisitGroup']] = relationship('VisitGroup', secondary='group_member', back_populates='visitor_party')


class AccountantEmployee(Employee):
    __tablename__ = 'accountant_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_accountant_employee'),
        PrimaryKeyConstraint('employee_id', name='accountant_employee_pkey'),
        {'comment': 'Сотрудники бухгалтерии зоопарка'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)


class Accrual(Base):
    __tablename__ = 'accrual'
    __table_args__ = (
        CheckConstraint('period_end >= period_start', name='accrual_period_check'),
        CheckConstraint('revenue_amount >= 0::numeric', name='accrual_revenue_amount_check'),
        ForeignKeyConstraint(['establishment_id'], ['service_establishment.establishment_id'], name='fk_accrual_establishment'),
        PrimaryKeyConstraint('accrual_id', name='accrual_pkey'),
        Index('idx_accrual_establishment_id', 'establishment_id'),
        {'comment': 'Начисления зоопарку от оплаченной выручки сервисных заведений'}
    )

    accrual_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    establishment_id: Mapped[int] = mapped_column(Integer, nullable=False)
    period_start: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    period_end: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    accrued_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    revenue_amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    accrual_amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    establishment: Mapped['ServiceEstablishment'] = relationship('ServiceEstablishment', back_populates='accrual')
    remittance: Mapped[list['Remittance']] = relationship('Remittance', back_populates='accrual')


class AdministrationEmployee(Employee):
    __tablename__ = 'administration_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_administration_employee'),
        PrimaryKeyConstraint('employee_id', name='administration_employee_pkey'),
        {'comment': 'Сотрудники администрации зоопарка'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)


class AnalystEmployee(Employee):
    __tablename__ = 'analyst_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_analyst_employee'),
        PrimaryKeyConstraint('employee_id', name='analyst_employee_pkey'),
        {'comment': 'Сотрудники аналитического отдела'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)


class ControllerEmployee(Employee):
    __tablename__ = 'controller_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_controller_employee'),
        PrimaryKeyConstraint('employee_id', name='controller_employee_pkey'),
        {'comment': 'Контролёры зоопарка'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)


class Department(Base):
    __tablename__ = 'department'
    __table_args__ = (
        ForeignKeyConstraint(['building_id'], ['building.building_id'], name='fk_department_building'),
        PrimaryKeyConstraint('department_id', name='department_pkey'),
        Index('idx_department_building_id', 'building_id'),
        {'comment': 'Подразделения зоопарка'}
    )

    department_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    building_id: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    department_type: Mapped[DepartmentType] = mapped_column(Enum(DepartmentType, values_callable=lambda cls: [member.value for member in cls], name='department_type'), nullable=False)

    building: Mapped['Building'] = relationship('Building', back_populates='department')
    employee: Mapped[list['Employee']] = relationship('Employee', secondary='department_chief', back_populates='department')
    animal: Mapped[list['Animal']] = relationship('Animal', back_populates='department')
    department_employee: Mapped[list['DepartmentEmployee']] = relationship('DepartmentEmployee', back_populates='department')
    department_visit: Mapped[list['DepartmentVisit']] = relationship('DepartmentVisit', back_populates='department')


class EstablishmentCatalogItem(Base):
    __tablename__ = 'establishment_catalog_item'
    __table_args__ = (
        CheckConstraint('unit_price >= 0::numeric', name='establishment_catalog_item_unit_price_check'),
        ForeignKeyConstraint(['catalog_item_id'], ['catalog_item.catalog_item_id'], name='fk_establishment_catalog_item_catalog'),
        ForeignKeyConstraint(['establishment_id'], ['service_establishment.establishment_id'], name='fk_establishment_catalog_item_establishment'),
        PrimaryKeyConstraint('establishment_id', 'catalog_item_id', name='establishment_catalog_item_pkey'),
        {'comment': 'Ассортимент товаров и услуг отдельных сервисных заведений'}
    )

    establishment_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    catalog_item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    unit_price: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))

    catalog_item: Mapped['CatalogItem'] = relationship('CatalogItem', back_populates='establishment_catalog_item')
    establishment: Mapped['ServiceEstablishment'] = relationship('ServiceEstablishment', back_populates='establishment_catalog_item')


t_group_member = Table(
    'group_member', Base.metadata,
    Column('group_party_id', String(12), primary_key=True),
    Column('visitor_party_id', String(12), primary_key=True),
    ForeignKeyConstraint(['group_party_id'], ['visit_group.party_id'], name='fk_group_party_id'),
    ForeignKeyConstraint(['visitor_party_id'], ['visitor.party_id'], name='fk_visitor_party_id'),
    PrimaryKeyConstraint('group_party_id', 'visitor_party_id', name='group_member_pkey')
)


class HousekeepingEmployee(Employee):
    __tablename__ = 'housekeeping_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_housekeeping_employee'),
        PrimaryKeyConstraint('employee_id', name='housekeeping_employee_pkey'),
        {'comment': 'Сотрудники хозяйственной службы зоопарка'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)


class KeeperEmployee(Employee):
    __tablename__ = 'keeper_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_keeper_employee'),
        PrimaryKeyConstraint('employee_id', name='keeper_employee_pkey'),
        {'comment': 'Смотрители за животными'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    feeding_record: Mapped[list['FeedingRecord']] = relationship('FeedingRecord', back_populates='employee')


class OfferedService(CatalogItem):
    __tablename__ = 'offered_service'
    __table_args__ = (
        CheckConstraint('duration_minutes IS NULL OR duration_minutes > 0', name='offered_service_duration_minutes_check'),
        ForeignKeyConstraint(['catalog_item_id'], ['catalog_item.catalog_item_id'], name='fk_offered_service_catalog_item'),
        PrimaryKeyConstraint('catalog_item_id', name='offered_service_pkey'),
        {'comment': 'Дополнительные сведения об услугах из каталога'}
    )

    catalog_item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer)


class Product(CatalogItem):
    __tablename__ = 'product'
    __table_args__ = (
        ForeignKeyConstraint(['catalog_item_id'], ['catalog_item.catalog_item_id'], name='fk_product_catalog_item'),
        PrimaryKeyConstraint('catalog_item_id', name='product_pkey'),
        {'comment': 'Дополнительные сведения о товарах из каталога'}
    )

    catalog_item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    description: Mapped[Optional[str]] = mapped_column(Text)


class ProgrammerEmployee(Employee):
    __tablename__ = 'programmer_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_programmer_employee'),
        PrimaryKeyConstraint('employee_id', name='programmer_employee_pkey'),
        {'comment': 'Программисты зоопарка'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)


class ServiceReceipt(Base):
    __tablename__ = 'service_receipt'
    __table_args__ = (
        CheckConstraint("payment_status = 'unpaid'::payment_status AND paid_at IS NULL OR payment_status = 'paid'::payment_status AND paid_at IS NOT NULL", name='service_receipt_payment_date_check'),
        ForeignKeyConstraint(['establishment_id'], ['service_establishment.establishment_id'], name='fk_service_receipt_establishment'),
        ForeignKeyConstraint(['visit_session_id'], ['visit_session.session_id'], name='fk_service_receipt_session'),
        PrimaryKeyConstraint('service_receipt_id', name='service_receipt_pkey'),
        Index('idx_service_receipt_establishment_id', 'establishment_id'),
        Index('idx_service_receipt_visit_session_id', 'visit_session_id'),
        {'comment': 'Сервисные чеки за товары и услуги, приобретённые посетителями'}
    )

    service_receipt_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    establishment_id: Mapped[int] = mapped_column(Integer, nullable=False)
    visit_session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    issued_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    payment_status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus, values_callable=lambda cls: [member.value for member in cls], name='payment_status'), nullable=False, server_default=text("'unpaid'::payment_status"))
    total_amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default=text('0'))
    paid_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)

    establishment: Mapped['ServiceEstablishment'] = relationship('ServiceEstablishment', back_populates='service_receipt')
    visit_session: Mapped['VisitSession'] = relationship('VisitSession', back_populates='service_receipt')
    zoo_receipt: Mapped[list['ZooReceipt']] = relationship('ZooReceipt', secondary='zoo_receipt_service_item', back_populates='service_receipt')
    service_receipt_item: Mapped[list['ServiceReceiptItem']] = relationship('ServiceReceiptItem', back_populates='service_receipt')
    service_refund: Mapped[list['ServiceRefund']] = relationship('ServiceRefund', back_populates='service_receipt')


class VeterinarianEmployee(Employee):
    __tablename__ = 'veterinarian_employee'
    __table_args__ = (
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_veterinarian_employee'),
        PrimaryKeyConstraint('employee_id', name='veterinarian_employee_pkey'),
        {'comment': 'Ветеринарные врачи зоопарка'}
    )

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    medical_record: Mapped[list['MedicalRecord']] = relationship('MedicalRecord', back_populates='veterinarian')


class ZooReceipt(Base):
    __tablename__ = 'zoo_receipt'
    __table_args__ = (
        ForeignKeyConstraint(['session_id'], ['visit_session.session_id'], name='fk_zoo_receipt_session'),
        ForeignKeyConstraint(['tariff_id'], ['tariff.tariff_id'], name='fk_zoo_receipt_tariff'),
        PrimaryKeyConstraint('zoo_receipt_id', name='zoo_receipt_pkey'),
        UniqueConstraint('session_id', name='zoo_receipt_session_id_key'),
        Index('idx_zoo_receipt_tariff_id', 'tariff_id'),
        {'comment': 'Итоговые чеки зоопарка за посещение с учётом тарифов и скидок'}
    )

    zoo_receipt_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    issued_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    tariff_id: Mapped[int] = mapped_column(Integer, nullable=False)
    tariff_amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    service_amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default=text('0'))
    discount_amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default=text('0'))
    total_amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus, values_callable=lambda cls: [member.value for member in cls], name='payment_status'), nullable=False, server_default=text("'unpaid'::payment_status"))

    service_receipt: Mapped[list['ServiceReceipt']] = relationship('ServiceReceipt', secondary='zoo_receipt_service_item', back_populates='zoo_receipt')
    session: Mapped['VisitSession'] = relationship('VisitSession', back_populates='zoo_receipt')
    tariff: Mapped['Tariff'] = relationship('Tariff', back_populates='zoo_receipt')
    receipt_discount: Mapped[list['ReceiptDiscount']] = relationship('ReceiptDiscount', back_populates='zoo_receipt')


class Animal(Base):
    __tablename__ = 'animal'
    __table_args__ = (
        CheckConstraint('birth_date IS NULL OR birth_date <= arrival_date', name='animal_bd_check'),
        CheckConstraint('birth_date IS NULL OR birth_date <= arrival_date', name='chk_animal_birth_before_arrival'),
        CheckConstraint('departure_date IS NULL OR departure_date >= arrival_date', name='animal_departure_date_check'),
        CheckConstraint('departure_date IS NULL OR departure_date >= arrival_date', name='chk_animal_departure_after_arrival'),
        ForeignKeyConstraint(['department_id'], ['department.department_id'], name='fk_animal_department'),
        ForeignKeyConstraint(['species_id'], ['species.species_id'], name='fk_animal_species'),
        PrimaryKeyConstraint('animal_id', name='animal_pkey'),
        Index('idx_animal_department_id', 'department_id'),
        Index('idx_animal_species_id', 'species_id'),
        {'comment': 'Сведения о животных, содержащихся в зоопарке'}
    )

    animal_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    species_id: Mapped[int] = mapped_column(Integer, nullable=False)
    department_id: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    arrival_date: Mapped[datetime.date] = mapped_column(Date, nullable=False, server_default=text('CURRENT_DATE'))
    sex: Mapped[Optional[Sex]] = mapped_column(Enum(Sex, values_callable=lambda cls: [member.value for member in cls], name='sex'))
    birth_date: Mapped[Optional[datetime.date]] = mapped_column(Date)
    departure_date: Mapped[Optional[datetime.date]] = mapped_column(Date)

    department: Mapped['Department'] = relationship('Department', back_populates='animal')
    species: Mapped['Species'] = relationship('Species', back_populates='animal')
    feeding_record: Mapped[list['FeedingRecord']] = relationship('FeedingRecord', back_populates='animal')
    medical_record: Mapped[list['MedicalRecord']] = relationship('MedicalRecord', back_populates='animal')


class AnimalDepartment(Department):
    __tablename__ = 'animal_department'
    __table_args__ = (
        ForeignKeyConstraint(['department_id'], ['department.department_id'], name='fk_animal_department'),
        PrimaryKeyConstraint('department_id', name='animal_department_pkey'),
        {'comment': 'Подразделения зоопарка, предназначенные для содержания животных'}
    )

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True)


t_department_chief = Table(
    'department_chief', Base.metadata,
    Column('department_id', Integer, primary_key=True),
    Column('employee_id', Integer, nullable=False),
    ForeignKeyConstraint(['department_id'], ['department.department_id'], name='fk_department_chief_department'),
    ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_department_chief_employee'),
    PrimaryKeyConstraint('department_id', name='department_chief_pkey'),
    UniqueConstraint('employee_id', name='department_chief_employee_id_key'),
    comment='Назначение руководителей подразделений зоопарка'
)


class DepartmentEmployee(Base):
    __tablename__ = 'department_employee'
    __table_args__ = (
        ForeignKeyConstraint(['department_id'], ['department.department_id'], name='fk_department_employee_department'),
        ForeignKeyConstraint(['employee_id'], ['employee.employee_id'], name='fk_department_employee_employee'),
        PrimaryKeyConstraint('department_id', 'employee_id', 'assigned_from', name='department_employee_pkey'),
        {'comment': 'История распределения сотрудников по подразделениям зоопарка'}
    )

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    assigned_from: Mapped[datetime.date] = mapped_column(Date, primary_key=True, server_default=text('CURRENT_DATE'))
    assigned_to: Mapped[Optional[datetime.date]] = mapped_column(Date)

    department: Mapped['Department'] = relationship('Department', back_populates='department_employee')
    employee: Mapped['Employee'] = relationship('Employee', back_populates='department_employee')


class DepartmentVisit(Base):
    __tablename__ = 'department_visit'
    __table_args__ = (
        ForeignKeyConstraint(['department_id'], ['department.department_id'], name='fk_department'),
        ForeignKeyConstraint(['session_id'], ['visit_session.session_id'], name='fk_visit_session'),
        PrimaryKeyConstraint('department_visit_id', name='department_visit_pkey'),
        Index('idx_department_visit_department_id', 'department_id'),
        Index('idx_department_visit_session_id', 'session_id'),
        Index('uq_department_visit_one_open_per_session', 'session_id', postgresql_where='(exited_at IS NULL)', unique=True),
        {'comment': 'Учет посещения зоопарка в рамках сеанса пользователей'}
    )

    department_visit_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    department_id: Mapped[int] = mapped_column(Integer, nullable=False)
    entered_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    exited_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)

    department: Mapped['Department'] = relationship('Department', back_populates='department_visit')
    session: Mapped['VisitSession'] = relationship('VisitSession', back_populates='department_visit')


class ReceiptDiscount(Base):
    __tablename__ = 'receipt_discount'
    __table_args__ = (
        ForeignKeyConstraint(['zoo_receipt_id'], ['zoo_receipt.zoo_receipt_id'], name='fk_receipt_discount_zoo_receipt'),
        PrimaryKeyConstraint('zoo_receipt_id', 'discount_type', name='receipt_discount_pkey'),
        {'comment': 'Скидки, применённые к итоговым чекам зоопарка'}
    )

    zoo_receipt_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    discount_type: Mapped[DiscountType] = mapped_column(Enum(DiscountType, values_callable=lambda cls: [member.value for member in cls], name='discount_type'), primary_key=True)
    discount_percent: Mapped[decimal.Decimal] = mapped_column(Numeric(5, 2), nullable=False)

    zoo_receipt: Mapped['ZooReceipt'] = relationship('ZooReceipt', back_populates='receipt_discount')


class Remittance(Base):
    __tablename__ = 'remittance'
    __table_args__ = (
        CheckConstraint('amount >= 0::numeric', name='remittance_plus'),
        ForeignKeyConstraint(['accrual_id'], ['accrual.accrual_id'], name='fk_remittance_accrual'),
        PrimaryKeyConstraint('remittance_id', name='remittance_pkey'),
        Index('idx_remittance_accrual_id', 'accrual_id'),
        {'comment': 'Учёт перечислений денежных средств по начислениям зоопарку'}
    )

    remittance_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    accrual_id: Mapped[int] = mapped_column(Integer, nullable=False)
    remitted_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    reference_number: Mapped[Optional[str]] = mapped_column(String(100))

    accrual: Mapped['Accrual'] = relationship('Accrual', back_populates='remittance')


class ServiceDepartment(Department):
    __tablename__ = 'service_department'
    __table_args__ = (
        ForeignKeyConstraint(['department_id'], ['department.department_id'], name='fk_service_department'),
        PrimaryKeyConstraint('department_id', name='service_department_pkey'),
        {'comment': 'Сервисные подразделения зоопарка'}
    )

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True)


class ServiceReceiptItem(Base):
    __tablename__ = 'service_receipt_item'
    __table_args__ = (
        CheckConstraint('line_total >= 0::numeric', name='total_check_up_zero'),
        CheckConstraint('quantity > 0::numeric', name='quan_check'),
        CheckConstraint('unit_price >= 0::numeric', name='unit_price_up_than_zero'),
        ForeignKeyConstraint(['catalog_item_id'], ['catalog_item.catalog_item_id'], name='fk_service_receipt_item_catalog'),
        ForeignKeyConstraint(['service_receipt_id'], ['service_receipt.service_receipt_id'], name='fk_service_receipt_item_receipt'),
        PrimaryKeyConstraint('service_receipt_id', 'line_number', name='service_receipt_item_pkey'),
        UniqueConstraint('service_receipt_id', 'catalog_item_id', name='service_receipt_item_service_receipt_id_catalog_item_id_key'),
        {'comment': 'Позиции сервисных чеков с количеством и ценами на момент покупки'}
    )

    service_receipt_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    line_number: Mapped[int] = mapped_column(Integer, primary_key=True)
    catalog_item_id: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    unit_price: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    line_total: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    catalog_item: Mapped['CatalogItem'] = relationship('CatalogItem', back_populates='service_receipt_item')
    service_receipt: Mapped['ServiceReceipt'] = relationship('ServiceReceipt', back_populates='service_receipt_item')


class ServiceRefund(Base):
    __tablename__ = 'service_refund'
    __table_args__ = (
        CheckConstraint('amount > 0::numeric', name='not_zero_ref'),
        CheckConstraint('processed_at IS NULL OR processed_at >= requested_at', name='dates_check'),
        CheckConstraint("status <> 'completed'::refund_status OR processed_at IS NOT NULL", name='service_refund_processed_at_check'),
        ForeignKeyConstraint(['service_receipt_id'], ['service_receipt.service_receipt_id'], name='fk_service_refund_receipt'),
        PrimaryKeyConstraint('refund_id', name='service_refund_pkey'),
        Index('idx_service_refund_service_receipt_id', 'service_receipt_id'),
        {'comment': 'Учёт возвратов денежных средств по сервисным чекам'}
    )

    refund_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    service_receipt_id: Mapped[int] = mapped_column(Integer, nullable=False)
    requested_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    amount: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[RefundStatus] = mapped_column(Enum(RefundStatus, values_callable=lambda cls: [member.value for member in cls], name='refund_status'), nullable=False, server_default=text("'requested'::refund_status"))
    processed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    reason: Mapped[Optional[str]] = mapped_column(Text)
    reference_number: Mapped[Optional[str]] = mapped_column(String(100))

    service_receipt: Mapped['ServiceReceipt'] = relationship('ServiceReceipt', back_populates='service_refund')


class TechnicalDepartment(Department):
    __tablename__ = 'technical_department'
    __table_args__ = (
        ForeignKeyConstraint(['department_id'], ['department.department_id'], name='fk_technical_department'),
        PrimaryKeyConstraint('department_id', name='technical_department_pkey'),
        {'comment': 'Служебно-технические подразделения зоопарка'}
    )

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True)


t_zoo_receipt_service_item = Table(
    'zoo_receipt_service_item', Base.metadata,
    Column('zoo_receipt_id', Integer, primary_key=True),
    Column('service_receipt_id', Integer, primary_key=True),
    ForeignKeyConstraint(['service_receipt_id'], ['service_receipt.service_receipt_id'], name='fk_zoo_receipt_service_item_service'),
    ForeignKeyConstraint(['zoo_receipt_id'], ['zoo_receipt.zoo_receipt_id'], name='fk_zoo_receipt_service_item_zoo'),
    PrimaryKeyConstraint('zoo_receipt_id', 'service_receipt_id', name='zoo_receipt_service_item_pkey'),
    UniqueConstraint('service_receipt_id', name='zoo_receipt_service_item_service_receipt_id_key'),
    comment='Связь итоговых чеков зоопарка с сервисными чеками, включёнными в совместную оплату'
)


class FeedingRecord(Base):
    __tablename__ = 'feeding_record'
    __table_args__ = (
        CheckConstraint('quantity_kg > 0::numeric', name='feeding_record_quantity_kg_check'),
        ForeignKeyConstraint(['animal_id'], ['animal.animal_id'], name='fk_feeding_record_animal'),
        ForeignKeyConstraint(['employee_id'], ['keeper_employee.employee_id'], name='fk_feeding_record_keeper'),
        PrimaryKeyConstraint('feeding_record_id', name='feeding_record_pkey'),
        Index('idx_feeding_record_animal_id', 'animal_id'),
        Index('idx_feeding_record_employee_id', 'employee_id'),
        {'comment': 'Учёт кормления животных зоопарка'}
    )

    feeding_record_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    animal_id: Mapped[int] = mapped_column(Integer, nullable=False)
    employee_id: Mapped[int] = mapped_column(Integer, nullable=False)
    feeding_time: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    food_description: Mapped[str] = mapped_column(String(255), nullable=False)
    quantity_kg: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 3), nullable=False)

    animal: Mapped['Animal'] = relationship('Animal', back_populates='feeding_record')
    employee: Mapped['KeeperEmployee'] = relationship('KeeperEmployee', back_populates='feeding_record')


class MedicalRecord(Base):
    __tablename__ = 'medical_record'
    __table_args__ = (
        ForeignKeyConstraint(['animal_id'], ['animal.animal_id'], name='fk_medical_record_animal'),
        ForeignKeyConstraint(['veterinarian_id'], ['veterinarian_employee.employee_id'], name='fk_medical_record_veterinarian'),
        PrimaryKeyConstraint('medical_record_id', name='medical_record_pkey'),
        Index('idx_medical_record_animal_id', 'animal_id'),
        Index('idx_medical_record_veterinarian_id', 'veterinarian_id'),
        {'comment': 'История ветеринарных осмотров и лечения животных'}
    )

    medical_record_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    animal_id: Mapped[int] = mapped_column(Integer, nullable=False)
    veterinarian_id: Mapped[int] = mapped_column(Integer, nullable=False)
    examination_date: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    diagnosis: Mapped[Optional[str]] = mapped_column(Text)
    treatment: Mapped[Optional[str]] = mapped_column(Text)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    animal: Mapped['Animal'] = relationship('Animal', back_populates='medical_record')
    veterinarian: Mapped['VeterinarianEmployee'] = relationship('VeterinarianEmployee', back_populates='medical_record')
