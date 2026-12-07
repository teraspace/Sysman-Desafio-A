SET SERVEROUTPUT ON
WHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK
DECLARE
    v_status USER_OBJECTS.STATUS%TYPE;
    v_pls_errors NUMBER;
    v_before_qty NUMBER;
    v_after_qty NUMBER;
    v_orders_before NUMBER;
    v_orders_after NUMBER;
    v_order_id NUMBER;
    v_run BINARY_INTEGER;
    v_rc BINARY_INTEGER;
    v_profiler_started BOOLEAN := FALSE;
    v_error_seen BOOLEAN := FALSE;

    PROCEDURE assert_true(p_id VARCHAR2, p_ok BOOLEAN, p_detail VARCHAR2) IS
    BEGIN
        IF p_ok THEN
            DBMS_OUTPUT.PUT_LINE('ASSERTION|PASS|' || p_id || '|' || p_detail);
        ELSE
            DBMS_OUTPUT.PUT_LINE('ASSERTION|FAIL|' || p_id || '|' || p_detail);
            RAISE_APPLICATION_ERROR(-20982, 'baseline assertion failed: ' || p_id);
        END IF;
    END;
BEGIN
    IF USER <> 'CHAR_BASELINE' THEN
        RAISE_APPLICATION_ERROR(-20991, 'baseline test must run as CHAR_BASELINE');
    END IF;
    SELECT status INTO v_status
      FROM user_objects
     WHERE object_name='TRG_STOCK_ALERT_CHECK' AND object_type='TRIGGER';
    SELECT COUNT(*) INTO v_pls_errors
      FROM user_errors
     WHERE name='TRG_STOCK_ALERT_CHECK'
       AND type='TRIGGER'
       AND text LIKE '%PLS-00405%';
    assert_true('B-01-INVALID', v_status='INVALID' AND v_pls_errors > 0,
                'exported trigger remains invalid with PLS-00405');

    SELECT qty_on_hand INTO v_before_qty
      FROM product_stock WHERE product_id=3001 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_orders_before FROM orders;

    v_rc := DBMS_PROFILER.START_PROFILER(
        run_comment => 'LEGACY-001 baseline ORA-04098 reproduction',
        run_number => v_run);
    assert_true('B-02-PROFILER-START', v_rc=0, 'DBMS_PROFILER started');
    v_profiler_started := TRUE;

    BEGIN
        pkg_inventory.place_order(
            p_warehouse_id => 2001,
            p_product_id => 3001,
            p_qty => 1,
            p_order_id => v_order_id);
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -4098 THEN
                v_error_seen := TRUE;
                DBMS_OUTPUT.PUT_LINE('RUNTIME_ERROR|' || SQLCODE || '|' || SQLERRM);
            ELSE
                DBMS_OUTPUT.PUT_LINE('UNEXPECTED_ERROR|' || SQLCODE || '|' || SQLERRM);
                RAISE;
            END IF;
    END;

    v_rc := DBMS_PROFILER.STOP_PROFILER;
    v_profiler_started := FALSE;
    assert_true('B-03-ORA-04098', v_error_seen,
                'PLACE_ORDER update must fail while the exported trigger is invalid');

    SELECT qty_on_hand INTO v_after_qty
      FROM product_stock WHERE product_id=3001 AND warehouse_id=2001;
    SELECT COUNT(*) INTO v_orders_after FROM orders;
    assert_true('B-04-ROLLBACK-STOCK', v_after_qty=v_before_qty,
                'stock stays at its pre-call quantity after package rollback');
    assert_true('B-05-ROLLBACK-ORDER', v_orders_after=v_orders_before,
                'order header and item are rolled back after the trigger error');
    assert_true('B-06-PROFILER-STOP', v_rc=0,
                'DBMS_PROFILER stopped and flushed the baseline run');
    DBMS_OUTPUT.PUT_LINE('PROFILER_RUN|' || v_run);
EXCEPTION
    WHEN OTHERS THEN
        IF v_profiler_started THEN
            BEGIN
                v_rc := DBMS_PROFILER.STOP_PROFILER;
            EXCEPTION WHEN OTHERS THEN NULL;
            END;
        END IF;
        RAISE;
END;
/
EXIT
