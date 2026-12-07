SET SERVEROUTPUT ON
WHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK
DECLARE
    v_run BINARY_INTEGER;
    v_rc BINARY_INTEGER;
    v_profiler_started BOOLEAN := FALSE;
    v_anchor DATE := TRUNC(SYSDATE);
    v_number NUMBER;
    v_count NUMBER;
    v_rows NUMBER;
    v_alert_id NUMBER;
    v_order_id NUMBER;
    v_qty NUMBER;
    v_flag VARCHAR2(20);
    v_orders_before NUMBER;
    v_orders_after NUMBER;
    v_low_alerts NUMBER;
    v_product_alerts NUMBER;
    v_open_alerts NUMBER;
    v_south_rows NUMBER;
    v_log_rows NUMBER;
    v_failed BOOLEAN := FALSE;
    v_assertions NUMBER := 0;

    PROCEDURE assert_true(p_id VARCHAR2, p_ok BOOLEAN, p_detail VARCHAR2) IS
    BEGIN
        v_assertions := v_assertions + 1;
        IF p_ok THEN
            DBMS_OUTPUT.PUT_LINE('ASSERTION|PASS|' || p_id || '|' || p_detail);
        ELSE
            DBMS_OUTPUT.PUT_LINE('ASSERTION|FAIL|' || p_id || '|' || p_detail);
            RAISE_APPLICATION_ERROR(-20983, 'candidate assertion failed: ' || p_id);
        END IF;
    END;
BEGIN
    IF USER <> 'CHAR_CANDIDATE' THEN
        RAISE_APPLICATION_ERROR(-20991, 'candidate suite must run as CHAR_CANDIDATE');
    END IF;
    v_rc := DBMS_PROFILER.START_PROFILER(
        run_comment => 'LEGACY-001 candidate characterization suite',
        run_number => v_run);
    assert_true('C-00-PROFILER-START', v_rc=0, 'DBMS_PROFILER started');
    v_profiler_started := TRUE;

    SELECT pkg_inventory.forecast_reorder_qty(3001, 2001)
      INTO v_number FROM dual;
    assert_true('C-01-FORECAST-WEIGHTED', v_number=64,
                'relative ISSUE dates yield CEIL(weighted daily demand * lead time * 1.2)=64');
    SELECT pkg_inventory.forecast_reorder_qty(3005, 2001)
      INTO v_number FROM dual;
    assert_true('C-02-FORECAST-FALLBACK', v_number=0,
                'no supplier and no ISSUE rows use fallback lead time with zero demand');

    UPDATE product_stock
       SET qty_on_hand=10, last_updated=SYSDATE
     WHERE product_id=3001 AND warehouse_id=2001;
    SELECT COUNT(*), MAX(qty_on_hand), MAX(suggested_qty)
      INTO v_count, v_qty, v_number
      FROM low_stock_alerts
     WHERE product_id=3001 AND warehouse_id=2001 AND resolved_flag='N';
    assert_true('C-03-THRESHOLD-EQUAL', v_count=1 AND v_qty=10 AND v_number=64,
                'quantity equal to minimum creates one alert with the forecast quantity');
    COMMIT;

    UPDATE product_stock
       SET qty_on_hand=18, last_updated=SYSDATE
     WHERE product_id=3002 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_count
      FROM low_stock_alerts WHERE product_id=3002 AND warehouse_id=2001 AND resolved_flag='N';
    assert_true('C-04-ABOVE-MINIMUM', v_count=0,
                'quantity above minimum does not create an alert');
    COMMIT;

    UPDATE product_stock
       SET qty_on_hand=6, last_updated=SYSDATE
     WHERE product_id=3004 AND warehouse_id=2001;
    SELECT COUNT(*), MIN(alert_id) INTO v_count, v_alert_id
      FROM low_stock_alerts WHERE product_id=3004 AND warehouse_id=2001 AND resolved_flag='N';
    assert_true('C-05-OPEN-ALERT-DEDUP', v_count=1 AND v_alert_id=5001,
                'existing unresolved alert is not duplicated by this trigger');
    COMMIT;

    UPDATE product_stock
       SET qty_on_hand=7, last_updated=SYSDATE
     WHERE product_id=3003 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_open_alerts
      FROM low_stock_alerts WHERE product_id=3003 AND warehouse_id=2001 AND resolved_flag='N';
    SELECT COUNT(*) INTO v_count
      FROM low_stock_alerts WHERE product_id=3003 AND warehouse_id=2001 AND resolved_flag='Y';
    assert_true('C-06-RESOLVED-HISTORY', v_open_alerts=1 AND v_count=1,
                'resolved history remains and a new unresolved alert is created');
    COMMIT;

    UPDATE product_stock
       SET qty_on_hand=4, last_updated=SYSDATE
     WHERE product_id=3005;
    v_rows := SQL%ROWCOUNT;
    SELECT COUNT(*) INTO v_count
      FROM low_stock_alerts
     WHERE product_id=3005 AND resolved_flag='N';
    SELECT COUNT(*) INTO v_product_alerts
      FROM low_stock_alerts
     WHERE product_id=3005 AND warehouse_id=2001 AND qty_on_hand=4 AND resolved_flag='N';
    SELECT COUNT(*) INTO v_south_rows
      FROM low_stock_alerts
     WHERE product_id=3005 AND warehouse_id=2002 AND qty_on_hand=4 AND resolved_flag='N';
    assert_true('C-07-MULTI-ROW', v_rows=2 AND v_count=2 AND v_product_alerts=1 AND v_south_rows=1,
                'both product/warehouse rows create one alert in one statement');
    COMMIT;

    SELECT qty_on_hand INTO v_qty
      FROM product_stock WHERE product_id=3001 AND warehouse_id=2001;
    UPDATE product_stock
       SET qty_on_hand=9, last_updated=SYSDATE
     WHERE product_id=3001 AND warehouse_id=2001;
    SELECT qty_on_hand INTO v_number
      FROM product_stock WHERE product_id=3001 AND warehouse_id=2001;
    assert_true('C-08-ROLLBACK-IN-TRANSACTION', v_number=9,
                'uncommitted stock update is visible inside the transaction');
    ROLLBACK;
    SELECT qty_on_hand INTO v_number
      FROM product_stock WHERE product_id=3001 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_count
      FROM low_stock_alerts WHERE product_id=3001 AND warehouse_id=2001 AND resolved_flag='N';
    assert_true('C-09-ROLLBACK-RESTORES', v_number=v_qty AND v_count=1,
                'rollback restores stock and does not remove the prior alert');

    SELECT COUNT(*) INTO v_orders_before FROM orders;
    BEGIN
        pkg_inventory.place_order(2001, 3001, 99, v_order_id);
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE=-20001 THEN v_failed := TRUE; ELSE RAISE; END IF;
    END;
    SELECT COUNT(*) INTO v_orders_after FROM orders;
    SELECT qty_on_hand INTO v_qty
      FROM product_stock WHERE product_id=3001 AND warehouse_id=2001;
    assert_true('C-10-INSUFFICIENT-STOCK', v_failed AND v_orders_after=v_orders_before AND v_qty=10,
                'insufficient-stock error is -20001 and leaves order and stock unchanged');

    pkg_inventory.place_order(2001, 3002, 2, v_order_id);
    SELECT status INTO v_flag FROM orders WHERE order_id=v_order_id;
    SELECT qty_on_hand INTO v_qty
      FROM product_stock WHERE product_id=3002 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_count
      FROM order_items WHERE order_id=v_order_id AND product_id=3002 AND qty_ordered=2;
    SELECT COUNT(*) INTO v_log_rows
      FROM stock_txn_log WHERE product_id=3002 AND warehouse_id=2001 AND txn_type='ISSUE' AND qty_change=-2;
    assert_true('C-11-PLACE-ORDER-SUCCESS', v_flag='FULFILLED' AND v_qty=16 AND v_count=1 AND v_log_rows=1,
                'successful order changes stock, creates item, and records autonomous issue log');

    pkg_inventory.receive_stock(3002, 2001, 3);
    SELECT qty_on_hand INTO v_qty
      FROM product_stock WHERE product_id=3002 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_count
      FROM stock_txn_log WHERE product_id=3002 AND warehouse_id=2001 AND txn_type='RECEIPT' AND qty_change=3;
    assert_true('C-12-RECEIVE-MATCHED', v_qty=19 AND v_count=1,
                'matched MERGE row increases stock and records receipt');

    pkg_inventory.receive_stock(3002, 2002, 3);
    SELECT COUNT(*) INTO v_south_rows
      FROM product_stock WHERE product_id=3002 AND warehouse_id=2002 AND qty_on_hand=3;
    assert_true('C-13-RECEIVE-NOT-MATCHED', v_south_rows=1,
                'unmatched MERGE branch inserts a new stock row');

    UPDATE orders SET status='CANCELLED' WHERE order_id=v_order_id;
    COMMIT;
    SELECT status INTO v_flag FROM orders WHERE order_id=v_order_id;
    SELECT qty_on_hand INTO v_qty
      FROM product_stock WHERE product_id=3002 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_count
      FROM stock_txn_log WHERE product_id=3002 AND warehouse_id=2001 AND txn_type='ADJUSTMENT' AND qty_change=2;
    assert_true('C-14-CANCEL-RESTOCK', v_flag='CANCELLED' AND v_qty=21 AND v_count=1,
                'cancel trigger autonomously restocks and records adjustment');

    pkg_inventory.receive_stock(3001, 2001, 2);
    SELECT qty_on_hand INTO v_qty
      FROM product_stock WHERE product_id=3001 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_count
      FROM low_stock_alerts WHERE product_id=3001 AND warehouse_id=2001 AND resolved_flag='N';
    SELECT COUNT(*) INTO v_low_alerts
      FROM low_stock_alerts WHERE product_id=3001 AND warehouse_id=2001 AND resolved_flag='Y';
    assert_true('C-15-RECEIPT-RESOLVES', v_qty=12 AND v_count=0 AND v_low_alerts=1,
                'receipt above minimum resolves the existing open alert');

    SELECT COUNT(*) INTO v_open_alerts
      FROM low_stock_alerts WHERE product_id=3004 AND warehouse_id=2001 AND resolved_flag='N';
    pkg_inventory.run_reorder_scan;
    SELECT COUNT(*) INTO v_count
      FROM low_stock_alerts WHERE product_id=3004 AND warehouse_id=2001 AND resolved_flag='N';
    SELECT MAX(suggested_qty) INTO v_number
      FROM low_stock_alerts WHERE product_id=3004 AND warehouse_id=2001 AND resolved_flag='N';
    SELECT COUNT(*) INTO v_product_alerts
      FROM low_stock_alerts
     WHERE product_id=3005 AND warehouse_id=2001 AND suggested_qty=0 AND resolved_flag='N';
    SELECT COUNT(*) INTO v_south_rows
      FROM low_stock_alerts
     WHERE product_id=3005 AND warehouse_id=2001 AND suggested_qty=5 AND resolved_flag='N';
    assert_true('C-16-SCAN-DUPLICATES', v_count=v_open_alerts+1 AND v_number=10 AND v_product_alerts=1 AND v_south_rows=1,
                'scan duplicates the open alert and floors the same product forecast from 0 to minimum 5');
    COMMIT;

    assert_true('C-17-TIME-ANCHOR', TRUNC(SYSDATE)=v_anchor,
                'day anchor did not cross midnight; no FIXED_DATE change was used');

    v_rc := DBMS_PROFILER.STOP_PROFILER;
    v_profiler_started := FALSE;
    assert_true('C-18-PROFILER-STOP', v_rc=0, 'DBMS_PROFILER stopped and flushed the candidate run');
    DBMS_OUTPUT.PUT_LINE('PROFILER_RUN|' || v_run);
    DBMS_OUTPUT.PUT_LINE('ASSERTION_COUNT|' || v_assertions);
EXCEPTION
    WHEN OTHERS THEN
        IF v_profiler_started THEN
            BEGIN
                v_rc := DBMS_PROFILER.STOP_PROFILER;
            EXCEPTION WHEN OTHERS THEN NULL;
            END;
        END IF;
        ROLLBACK;
        RAISE;
END;
/
EXIT
