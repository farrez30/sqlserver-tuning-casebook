SET NOCOUNT ON;
GO
CREATE TABLE dbo.customers (
    customer_id   INT           NOT NULL CONSTRAINT pk_customers PRIMARY KEY,
    customer_code VARCHAR(12)   NOT NULL,
    name          NVARCHAR(100) NOT NULL,
    region        CHAR(2)       NOT NULL,
    created_at    DATE          NOT NULL
);
GO
CREATE TABLE dbo.products (
    product_id INT           NOT NULL CONSTRAINT pk_products PRIMARY KEY,
    sku        VARCHAR(20)   NOT NULL,
    name       NVARCHAR(100) NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL
);
GO
CREATE TABLE dbo.orders (
    order_id     INT           NOT NULL CONSTRAINT pk_orders PRIMARY KEY,
    customer_id  INT           NOT NULL,
    order_ref    VARCHAR(20)   NOT NULL,   -- reference from an external web shop
    order_date   DATE          NOT NULL,
    status       VARCHAR(10)   NOT NULL,
    total_amount DECIMAL(14,2) NOT NULL
);
GO
CREATE TABLE dbo.invoices (
    invoice_id   INT           NOT NULL CONSTRAINT pk_invoices PRIMARY KEY,
    order_id     INT           NOT NULL,
    customer_id  INT           NOT NULL,
    invoice_date DATE          NOT NULL,
    due_date     DATE          NOT NULL,
    status       VARCHAR(8)    NOT NULL,   -- OPEN, PAID, VOID
    amount_due   DECIMAL(14,2) NOT NULL,
    amount_paid  DECIMAL(14,2) NOT NULL
);
GO
CREATE TABLE dbo.stock_moves (
    move_id    INT         NOT NULL CONSTRAINT pk_stock_moves PRIMARY KEY,
    product_id INT         NOT NULL,
    move_date  DATE        NOT NULL,
    move_type  VARCHAR(3)  NOT NULL,       -- IN or OUT
    qty        INT         NOT NULL        -- signed: OUT is negative
);
GO
