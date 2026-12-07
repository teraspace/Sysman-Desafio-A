-- Complete, synthetic and reproducible fixture. Dates are relative to the
-- run's SYSDATE; FIXED_DATE is not changed. IDs and logical keys are stable.
SET DEFINE OFF
SET SERVEROUTPUT ON
WHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK

BEGIN
    IF USER NOT IN ('CHAR_BASELINE', 'CHAR_CANDIDATE') THEN
        RAISE_APPLICATION_ERROR(-20991, 'seed-v2 is restricted to CHAR_* owners');
    END IF;
END;
/

INSERT INTO suppliers (supplier_id, supplier_name, lead_time_days, contact_email)
VALUES (1001, 'Synthetic Supplier A', 7, 'supplier-a@example.test');
INSERT INTO suppliers (supplier_id, supplier_name, lead_time_days, contact_email)
VALUES (1002, 'Synthetic Supplier B', 14, 'supplier-b@example.test');

INSERT INTO warehouses (warehouse_id, warehouse_name, location)
VALUES (2001, 'Synthetic North', 'LAB-NORTH');
INSERT INTO warehouses (warehouse_id, warehouse_name, location)
VALUES (2002, 'Synthetic South', 'LAB-SOUTH');

INSERT INTO products (product_id, sku, product_name, unit_price, supplier_id, reorder_min, active_flag)
VALUES (3001, 'LAB-LOW', 'Threshold and forecast case', 10.00, 1001, 10, 'Y');
INSERT INTO products (product_id, sku, product_name, unit_price, supplier_id, reorder_min, active_flag)
VALUES (3002, 'LAB-ABOVE', 'Above threshold case', 20.00, 1002, 10, 'Y');
INSERT INTO products (product_id, sku, product_name, unit_price, supplier_id, reorder_min, active_flag)
VALUES (3003, 'LAB-RESOLVED', 'Resolved history case', 30.00, 1001, 10, 'Y');
INSERT INTO products (product_id, sku, product_name, unit_price, supplier_id, reorder_min, active_flag)
VALUES (3004, 'LAB-OPEN', 'Existing open alert case', 40.00, 1002, 10, 'Y');
INSERT INTO products (product_id, sku, product_name, unit_price, supplier_id, reorder_min, active_flag)
VALUES (3005, 'LAB-MULTI', 'Multi-row and supplier fallback case', 50.00, NULL, 5, 'Y');

INSERT INTO product_stock (product_id, warehouse_id, qty_on_hand, last_updated) VALUES (3001, 2001, 12, SYSDATE);
INSERT INTO product_stock (product_id, warehouse_id, qty_on_hand, last_updated) VALUES (3002, 2001, 20, SYSDATE);
INSERT INTO product_stock (product_id, warehouse_id, qty_on_hand, last_updated) VALUES (3003, 2001, 8, SYSDATE);
INSERT INTO product_stock (product_id, warehouse_id, qty_on_hand, last_updated) VALUES (3004, 2001, 7, SYSDATE);
INSERT INTO product_stock (product_id, warehouse_id, qty_on_hand, last_updated) VALUES (3005, 2001, 10, SYSDATE);
INSERT INTO product_stock (product_id, warehouse_id, qty_on_hand, last_updated) VALUES (3005, 2002, 12, SYSDATE);

INSERT INTO orders (order_id, warehouse_id, order_date, status) VALUES (4001, 2001, SYSDATE - 4, 'FULFILLED');
INSERT INTO order_items (order_item_id, order_id, product_id, qty_ordered) VALUES (4001, 4001, 3002, 2);

INSERT INTO low_stock_alerts
    (alert_id, product_id, warehouse_id, qty_on_hand, suggested_qty, raised_on, resolved_flag)
VALUES (5001, 3004, 2001, 7, 10, CAST(SYSDATE - 2 AS TIMESTAMP), 'N');
INSERT INTO low_stock_alerts
    (alert_id, product_id, warehouse_id, qty_on_hand, suggested_qty, raised_on, resolved_flag)
VALUES (5002, 3003, 2001, 8, 12, CAST(SYSDATE - 3 AS TIMESTAMP), 'Y');

INSERT INTO stock_txn_log
    (log_id, product_id, warehouse_id, txn_type, qty_change, txn_time, performed_by)
VALUES (6001, 3001, 2001, 'ISSUE', -10, CAST(SYSDATE - 1 AS TIMESTAMP), 'SEED_V2');
INSERT INTO stock_txn_log
    (log_id, product_id, warehouse_id, txn_type, qty_change, txn_time, performed_by)
VALUES (6002, 3001, 2001, 'ISSUE', -5, CAST(SYSDATE - 2 AS TIMESTAMP), 'SEED_V2');

COMMIT;

DECLARE
    v_count NUMBER;
    PROCEDURE assert_count(p_name VARCHAR2, p_expected NUMBER, p_actual NUMBER) IS
    BEGIN
        IF p_expected <> p_actual THEN
            RAISE_APPLICATION_ERROR(-20980, 'seed-v2 count mismatch: ' || p_name);
        END IF;
        DBMS_OUTPUT.PUT_LINE('SEED_ASSERT|PASS|' || p_name || '|' || p_actual);
    END;
BEGIN
    SELECT COUNT(*) INTO v_count FROM suppliers; assert_count('SUPPLIERS', 2, v_count);
    SELECT COUNT(*) INTO v_count FROM warehouses; assert_count('WAREHOUSES', 2, v_count);
    SELECT COUNT(*) INTO v_count FROM products; assert_count('PRODUCTS', 5, v_count);
    SELECT COUNT(*) INTO v_count FROM product_stock; assert_count('PRODUCT_STOCK', 6, v_count);
    SELECT COUNT(*) INTO v_count FROM orders; assert_count('ORDERS', 1, v_count);
    SELECT COUNT(*) INTO v_count FROM order_items; assert_count('ORDER_ITEMS', 1, v_count);
    SELECT COUNT(*) INTO v_count FROM low_stock_alerts; assert_count('LOW_STOCK_ALERTS', 2, v_count);
    SELECT COUNT(*) INTO v_count FROM stock_txn_log; assert_count('STOCK_TXN_LOG', 2, v_count);
    DBMS_OUTPUT.PUT_LINE('SEED_ANCHOR_DAY|' || TO_CHAR(TRUNC(SYSDATE), 'YYYY-MM-DD'));
END;
/

EXIT
