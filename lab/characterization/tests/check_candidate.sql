SET SERVEROUTPUT ON
WHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK
DECLARE
    v_status USER_OBJECTS.STATUS%TYPE;
    v_errors NUMBER;
BEGIN
    IF USER <> 'CHAR_CANDIDATE' THEN
        RAISE_APPLICATION_ERROR(-20991, 'candidate check must run as CHAR_CANDIDATE');
    END IF;
    SELECT status INTO v_status
      FROM user_objects
     WHERE object_name='TRG_STOCK_ALERT_CHECK' AND object_type='TRIGGER';
    SELECT COUNT(*) INTO v_errors
      FROM user_errors
     WHERE name='TRG_STOCK_ALERT_CHECK' AND type='TRIGGER';
    IF v_status <> 'VALID' OR v_errors <> 0 THEN
        RAISE_APPLICATION_ERROR(-20981, 'candidate trigger must compile valid with no diagnostics');
    END IF;
    DBMS_OUTPUT.PUT_LINE('COMPILE_ASSERT|PASS|TRG_STOCK_ALERT_CHECK|VALID|ERRORS=0');
END;
/
EXIT
