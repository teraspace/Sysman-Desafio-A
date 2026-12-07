-- Generated only from assessment/exports produced by Oracle.
-- Target owner: CHAR_CANDIDATE; variant: candidate.
SET DEFINE OFF
SET SERVEROUTPUT ON
WHENEVER SQLERROR EXIT SQL.SQLCODE
DECLARE BEGIN IF USER <> 'CHAR_CANDIDATE' THEN RAISE_APPLICATION_ERROR(-20991, 'Wrong schema for install'); END IF; END;
/
ALTER SESSION SET PLSQL_OPTIMIZE_LEVEL=1;

CREATE SEQUENCE ISEQ$$_73065 MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 NOCYCLE CACHE 20;
CREATE SEQUENCE ISEQ$$_73068 MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 NOCYCLE CACHE 20;
CREATE SEQUENCE ISEQ$$_73071 MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 NOCYCLE CACHE 20;
CREATE SEQUENCE ISEQ$$_73077 MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 NOCYCLE CACHE 20;
CREATE SEQUENCE ISEQ$$_73080 MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 NOCYCLE CACHE 20;
CREATE SEQUENCE ISEQ$$_73083 MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 NOCYCLE CACHE 20;
CREATE SEQUENCE ISEQ$$_73086 MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 NOCYCLE CACHE 20;

CREATE TABLE SUPPLIERS (
  SUPPLIER_ID NUMBER DEFAULT ISEQ$$_73065.nextval NOT NULL,
  SUPPLIER_NAME VARCHAR2(120 BYTE) NOT NULL,
  LEAD_TIME_DAYS NUMBER(3,0) NOT NULL,
  CONTACT_EMAIL VARCHAR2(120 BYTE),
  PRIMARY KEY (SUPPLIER_ID)
);

CREATE TABLE WAREHOUSES (
  WAREHOUSE_ID NUMBER DEFAULT ISEQ$$_73068.nextval NOT NULL,
  WAREHOUSE_NAME VARCHAR2(120 BYTE) NOT NULL,
  LOCATION VARCHAR2(200 BYTE),
  PRIMARY KEY (WAREHOUSE_ID)
);

CREATE TABLE PRODUCTS (
  PRODUCT_ID NUMBER DEFAULT ISEQ$$_73071.nextval NOT NULL,
  SKU VARCHAR2(40 BYTE) NOT NULL,
  PRODUCT_NAME VARCHAR2(150 BYTE) NOT NULL,
  UNIT_PRICE NUMBER(10,2) NOT NULL,
  SUPPLIER_ID NUMBER,
  REORDER_MIN NUMBER(8,0) DEFAULT 10 NOT NULL,
  ACTIVE_FLAG CHAR(1 BYTE) DEFAULT 'Y',
  CHECK (active_flag IN ('Y','N')),
  PRIMARY KEY (PRODUCT_ID),
  FOREIGN KEY (SUPPLIER_ID) REFERENCES SUPPLIERS (SUPPLIER_ID),
  UNIQUE (SKU)
);

CREATE TABLE PRODUCT_STOCK (
  PRODUCT_ID NUMBER NOT NULL,
  WAREHOUSE_ID NUMBER NOT NULL,
  QTY_ON_HAND NUMBER(10,0) DEFAULT 0 NOT NULL,
  LAST_UPDATED DATE DEFAULT SYSDATE,
  CONSTRAINT CHK_QTY_NON_NEGATIVE CHECK (qty_on_hand >= 0),
  CONSTRAINT PK_PRODUCT_STOCK PRIMARY KEY (PRODUCT_ID, WAREHOUSE_ID),
  FOREIGN KEY (PRODUCT_ID) REFERENCES PRODUCTS (PRODUCT_ID),
  FOREIGN KEY (WAREHOUSE_ID) REFERENCES WAREHOUSES (WAREHOUSE_ID)
);

CREATE TABLE ORDERS (
  ORDER_ID NUMBER DEFAULT ISEQ$$_73077.nextval NOT NULL,
  WAREHOUSE_ID NUMBER NOT NULL,
  ORDER_DATE DATE DEFAULT SYSDATE NOT NULL,
  STATUS VARCHAR2(20 BYTE) DEFAULT 'PLACED',
  CHECK (status IN ('PLACED','FULFILLED','CANCELLED')),
  PRIMARY KEY (ORDER_ID),
  FOREIGN KEY (WAREHOUSE_ID) REFERENCES WAREHOUSES (WAREHOUSE_ID)
);

CREATE TABLE ORDER_ITEMS (
  ORDER_ITEM_ID NUMBER DEFAULT ISEQ$$_73080.nextval NOT NULL,
  ORDER_ID NUMBER NOT NULL,
  PRODUCT_ID NUMBER NOT NULL,
  QTY_ORDERED NUMBER(8,0) NOT NULL,
  CHECK (qty_ordered > 0),
  PRIMARY KEY (ORDER_ITEM_ID),
  FOREIGN KEY (ORDER_ID) REFERENCES ORDERS (ORDER_ID),
  FOREIGN KEY (PRODUCT_ID) REFERENCES PRODUCTS (PRODUCT_ID)
);

CREATE TABLE LOW_STOCK_ALERTS (
  ALERT_ID NUMBER DEFAULT ISEQ$$_73086.nextval NOT NULL,
  PRODUCT_ID NUMBER NOT NULL,
  WAREHOUSE_ID NUMBER NOT NULL,
  QTY_ON_HAND NUMBER(10,0) NOT NULL,
  SUGGESTED_QTY NUMBER(10,0) NOT NULL,
  RAISED_ON TIMESTAMP(6) DEFAULT SYSTIMESTAMP,
  RESOLVED_FLAG CHAR(1 BYTE) DEFAULT 'N',
  CHECK (resolved_flag IN ('Y','N')),
  PRIMARY KEY (ALERT_ID)
);

CREATE TABLE STOCK_TXN_LOG (
  LOG_ID NUMBER DEFAULT ISEQ$$_73083.nextval NOT NULL,
  PRODUCT_ID NUMBER NOT NULL,
  WAREHOUSE_ID NUMBER NOT NULL,
  TXN_TYPE VARCHAR2(20 BYTE) NOT NULL,
  QTY_CHANGE NUMBER(10,0) NOT NULL,
  TXN_TIME TIMESTAMP(6) DEFAULT SYSTIMESTAMP,
  PERFORMED_BY VARCHAR2(60 BYTE) DEFAULT USER,
  PRIMARY KEY (LOG_ID)
);

CREATE OR REPLACE VIEW VW_MONTHLY_CONSUMPTION AS
SELECT
    p.sku,
    p.product_name,
    TO_CHAR(l.txn_time, 'YYYY-MM') AS txn_month,
    SUM(ABS(l.qty_change)) AS units_issued
FROM stock_txn_log l
JOIN products p ON p.product_id = l.product_id
WHERE l.txn_type = 'ISSUE'
GROUP BY p.sku, p.product_name, TO_CHAR(l.txn_time, 'YYYY-MM');

CREATE OR REPLACE VIEW VW_OPEN_REORDER_ALERTS AS
SELECT
    a.alert_id,
    p.sku,
    p.product_name,
    w.warehouse_name,
    a.qty_on_hand,
    a.suggested_qty,
    s.supplier_name,
    s.lead_time_days,
    a.raised_on
FROM low_stock_alerts a
JOIN products p ON p.product_id = a.product_id
JOIN warehouses w ON w.warehouse_id = a.warehouse_id
LEFT JOIN suppliers s ON s.supplier_id = p.supplier_id
WHERE a.resolved_flag = 'N';

CREATE OR REPLACE VIEW VW_STOCK_HEALTH AS
SELECT
    p.sku,
    p.product_name,
    w.warehouse_name,
    ps.qty_on_hand,
    p.reorder_min,
    CASE
        WHEN ps.qty_on_hand = 0 THEN 'OUT OF STOCK'
        WHEN ps.qty_on_hand <= p.reorder_min THEN 'LOW STOCK'
        ELSE 'HEALTHY'
    END AS stock_status,
    ps.last_updated
FROM product_stock ps
JOIN products p ON p.product_id = ps.product_id
JOIN warehouses w ON w.warehouse_id = ps.warehouse_id;

CREATE OR REPLACE VIEW VW_TOP_MOVING_PRODUCTS AS
SELECT "SKU","PRODUCT_NAME","UNITS_ISSUED_30D" FROM (
    SELECT
        p.sku,
        p.product_name,
        SUM(ABS(l.qty_change)) AS units_issued_30d
    FROM stock_txn_log l
    JOIN products p ON p.product_id = l.product_id
    WHERE l.txn_type = 'ISSUE'
      AND l.txn_time >= SYSDATE - 30
    GROUP BY p.sku, p.product_name
    ORDER BY units_issued_30d DESC
) WHERE ROWNUM <= 10;

CREATE OR REPLACE PACKAGE pkg_inventory AS

    -- Places a new sales order and its line items in one transaction
    PROCEDURE place_order (
        p_warehouse_id  IN NUMBER,
        p_product_id    IN NUMBER,
        p_qty           IN NUMBER,
        p_order_id      OUT NUMBER
    );

    -- Receives stock from a supplier (goods-in)
    PROCEDURE receive_stock (
        p_product_id    IN NUMBER,
        p_warehouse_id  IN NUMBER,
        p_qty           IN NUMBER
    );

    -- Weighted moving average forecast -> suggested reorder quantity
    FUNCTION forecast_reorder_qty (
        p_product_id    IN NUMBER,
        p_warehouse_id  IN NUMBER,
        p_lookback_days IN NUMBER DEFAULT 30
    ) RETURN NUMBER;

    -- Runs forecast for every product/warehouse and raises alerts
    PROCEDURE run_reorder_scan;

END pkg_inventory;
/

CREATE OR REPLACE PACKAGE BODY pkg_inventory AS

    -- -----------------------------------------------------------------
    -- Internal helper: writes to the audit log via autonomous
    -- transaction so the log entry persists even if the caller's
    -- transaction later rolls back.
    -- -----------------------------------------------------------------
    PROCEDURE log_txn (
        p_product_id   IN NUMBER,
        p_warehouse_id IN NUMBER,
        p_txn_type     IN VARCHAR2,
        p_qty_change   IN NUMBER
    ) IS
        PRAGMA AUTONOMOUS_TRANSACTION;
    BEGIN
        INSERT INTO stock_txn_log (product_id, warehouse_id, txn_type, qty_change)
        VALUES (p_product_id, p_warehouse_id, p_txn_type, p_qty_change);
        COMMIT;
    END log_txn;

    -- -----------------------------------------------------------------
    PROCEDURE place_order (
        p_warehouse_id  IN NUMBER,
        p_product_id    IN NUMBER,
        p_qty           IN NUMBER,
        p_order_id      OUT NUMBER
    ) IS
        v_available NUMBER;
    BEGIN
        SELECT qty_on_hand INTO v_available
        FROM product_stock
        WHERE product_id = p_product_id AND warehouse_id = p_warehouse_id
        FOR UPDATE;  -- lock the row to prevent race conditions on concurrent orders

        IF v_available < p_qty THEN
            RAISE_APPLICATION_ERROR(-20001,
                'Insufficient stock: available ' || v_available || ', requested ' || p_qty);
        END IF;

        INSERT INTO orders (warehouse_id) VALUES (p_warehouse_id)
        RETURNING order_id INTO p_order_id;

        INSERT INTO order_items (order_id, product_id, qty_ordered)
        VALUES (p_order_id, p_product_id, p_qty);

        UPDATE product_stock
        SET qty_on_hand = qty_on_hand - p_qty, last_updated = SYSDATE
        WHERE product_id = p_product_id AND warehouse_id = p_warehouse_id;

        UPDATE orders SET status = 'FULFILLED' WHERE order_id = p_order_id;

        log_txn(p_product_id, p_warehouse_id, 'ISSUE', -p_qty);

        COMMIT;
    EXCEPTION
        WHEN OTHERS THEN
            ROLLBACK;
            RAISE;
    END place_order;

    -- -----------------------------------------------------------------
    PROCEDURE receive_stock (
        p_product_id    IN NUMBER,
        p_warehouse_id  IN NUMBER,
        p_qty           IN NUMBER
    ) IS
    BEGIN
        MERGE INTO product_stock ps
        USING (SELECT p_product_id AS product_id, p_warehouse_id AS warehouse_id FROM dual) src
        ON (ps.product_id = src.product_id AND ps.warehouse_id = src.warehouse_id)
        WHEN MATCHED THEN
            UPDATE SET qty_on_hand = qty_on_hand + p_qty, last_updated = SYSDATE
        WHEN NOT MATCHED THEN
            INSERT (product_id, warehouse_id, qty_on_hand, last_updated)
            VALUES (p_product_id, p_warehouse_id, p_qty, SYSDATE);

        log_txn(p_product_id, p_warehouse_id, 'RECEIPT', p_qty);

        COMMIT;
    EXCEPTION
        WHEN OTHERS THEN
            ROLLBACK;
            RAISE;
    END receive_stock;

    -- -----------------------------------------------------------------
    -- Forecast engine: gives more weight to recent consumption days
    -- (a simple linear-weighted moving average), then adds a buffer
    -- proportional to the supplier's lead time.
    -- -----------------------------------------------------------------
    FUNCTION forecast_reorder_qty (
        p_product_id    IN NUMBER,
        p_warehouse_id  IN NUMBER,
        p_lookback_days IN NUMBER DEFAULT 30
    ) RETURN NUMBER IS
        v_weighted_daily_avg NUMBER := 0;
        v_lead_time          NUMBER := 7;
        v_suggested_qty      NUMBER;
    BEGIN
        -- Weighted moving average: each day's consumption is weighted
        -- by recency (day 1 ago = weight 30, day 30 ago = weight 1)
        SELECT NVL(SUM(daily_qty * weight) / NULLIF(SUM(weight), 0), 0)
        INTO v_weighted_daily_avg
        FROM (
            SELECT
                TRUNC(txn_time) AS txn_day,
                SUM(ABS(qty_change)) AS daily_qty,
                (p_lookback_days - (TRUNC(SYSDATE) - TRUNC(txn_time))) AS weight
            FROM stock_txn_log
            WHERE product_id = p_product_id
              AND warehouse_id = p_warehouse_id
              AND txn_type = 'ISSUE'
              AND txn_time >= SYSDATE - p_lookback_days
            GROUP BY TRUNC(txn_time)
        );

        BEGIN
            SELECT s.lead_time_days INTO v_lead_time
            FROM products p JOIN suppliers s ON s.supplier_id = p.supplier_id
            WHERE p.product_id = p_product_id;
        EXCEPTION
            WHEN NO_DATA_FOUND THEN v_lead_time := 7;  -- fallback default
        END;

        -- Suggested qty = expected demand during lead time + 20% safety buffer
        v_suggested_qty := CEIL(v_weighted_daily_avg * v_lead_time * 1.2);

        RETURN v_suggested_qty;
    END forecast_reorder_qty;

    -- -----------------------------------------------------------------
    PROCEDURE run_reorder_scan IS
        v_suggested NUMBER;
    BEGIN
        FOR r IN (
            SELECT ps.product_id, ps.warehouse_id, ps.qty_on_hand, p.reorder_min
            FROM product_stock ps
            JOIN products p ON p.product_id = ps.product_id
            WHERE p.active_flag = 'Y'
        ) LOOP
            IF r.qty_on_hand <= r.reorder_min THEN
                v_suggested := pkg_inventory.forecast_reorder_qty(r.product_id, r.warehouse_id);

                INSERT INTO low_stock_alerts
                    (product_id, warehouse_id, qty_on_hand, suggested_qty)
                VALUES
                    (r.product_id, r.warehouse_id, r.qty_on_hand, GREATEST(v_suggested, r.reorder_min));
            END IF;
        END LOOP;
        COMMIT;
    END run_reorder_scan;

END pkg_inventory;
/

CREATE OR REPLACE TRIGGER trg_order_cancel_restock
AFTER UPDATE OF status ON orders
FOR EACH ROW
WHEN (NEW.status = 'CANCELLED' AND OLD.status = 'FULFILLED')
DECLARE
    PRAGMA AUTONOMOUS_TRANSACTION;
BEGIN
    FOR item IN (SELECT product_id, qty_ordered FROM order_items WHERE order_id = :NEW.order_id) LOOP
        UPDATE product_stock
        SET qty_on_hand = qty_on_hand + item.qty_ordered, last_updated = SYSDATE
        WHERE product_id = item.product_id AND warehouse_id = :NEW.warehouse_id;

        INSERT INTO stock_txn_log (product_id, warehouse_id, txn_type, qty_change)
        VALUES (item.product_id, :NEW.warehouse_id, 'ADJUSTMENT', item.qty_ordered);
    END LOOP;
    COMMIT;
END trg_order_cancel_restock;
/
SHOW ERRORS TRIGGER TRG_ORDER_CANCEL_RESTOCK

CREATE OR REPLACE TRIGGER trg_resolve_alert_on_receipt
AFTER UPDATE OF qty_on_hand ON product_stock
FOR EACH ROW
WHEN (NEW.qty_on_hand > OLD.qty_on_hand)
DECLARE
    PRAGMA AUTONOMOUS_TRANSACTION;
    v_reorder_min NUMBER;
BEGIN
    SELECT reorder_min INTO v_reorder_min FROM products WHERE product_id = :NEW.product_id;

    IF :NEW.qty_on_hand > v_reorder_min THEN
        UPDATE low_stock_alerts
        SET resolved_flag = 'Y'
        WHERE product_id = :NEW.product_id
          AND warehouse_id = :NEW.warehouse_id
          AND resolved_flag = 'N';
    END IF;
    COMMIT;
END trg_resolve_alert_on_receipt;
/
SHOW ERRORS TRIGGER TRG_RESOLVE_ALERT_ON_RECEIPT

CREATE OR REPLACE TRIGGER trg_stock_alert_check
FOR UPDATE OF qty_on_hand ON product_stock
COMPOUND TRIGGER

    TYPE t_rowid_tab IS TABLE OF ROWID INDEX BY PLS_INTEGER;
    v_rows t_rowid_tab;
    v_cnt  PLS_INTEGER := 0;
    v_reorder_min NUMBER;

    AFTER EACH ROW IS
    BEGIN
        SELECT reorder_min INTO v_reorder_min
        FROM products WHERE product_id = :NEW.product_id;
        IF :NEW.qty_on_hand <= v_reorder_min THEN
            v_cnt := v_cnt + 1;
            v_rows(v_cnt) := :NEW.ROWID;
        END IF;
    END AFTER EACH ROW;

    AFTER STATEMENT IS
        v_product_id   NUMBER;
        v_warehouse_id NUMBER;
        v_qty          NUMBER;
        v_suggested    NUMBER;
        v_already      NUMBER;
    BEGIN
        FOR i IN 1 .. v_cnt LOOP
            SELECT product_id, warehouse_id, qty_on_hand
            INTO v_product_id, v_warehouse_id, v_qty
            FROM product_stock
            WHERE ROWID = v_rows(i);

            -- avoid duplicate unresolved alerts for the same product/warehouse
            SELECT COUNT(*) INTO v_already
            FROM low_stock_alerts
            WHERE product_id = v_product_id
              AND warehouse_id = v_warehouse_id
              AND resolved_flag = 'N';

            IF v_already = 0 THEN
                v_suggested := pkg_inventory.forecast_reorder_qty(v_product_id, v_warehouse_id);

                INSERT INTO low_stock_alerts
                    (product_id, warehouse_id, qty_on_hand, suggested_qty)
                VALUES
                    (v_product_id, v_warehouse_id, v_qty, v_suggested);
            END IF;
        END LOOP;
    END AFTER STATEMENT;

END trg_stock_alert_check;
/
SHOW ERRORS TRIGGER TRG_STOCK_ALERT_CHECK
