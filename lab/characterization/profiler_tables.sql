-- Minimal Oracle DBMS_PROFILER tables, matching the shipped proftab.sql
-- collector schema. Run once per fresh CHAR_* schema; never rerun this file
-- after collecting evidence because the Oracle script drops all prior runs.
SET DEFINE OFF
WHENEVER SQLERROR EXIT SQL.SQLCODE

BEGIN
  IF USER NOT IN ('CHAR_BASELINE','CHAR_CANDIDATE') THEN
    RAISE_APPLICATION_ERROR(-20991, 'Profiler tables are restricted to CHAR_* owners');
  END IF;
END;
/

CREATE TABLE plsql_profiler_runs (
  runid NUMBER PRIMARY KEY,
  related_run NUMBER,
  run_owner VARCHAR2(128),
  run_date DATE,
  run_comment VARCHAR2(2047),
  run_total_time NUMBER,
  run_system_info VARCHAR2(2047),
  run_comment1 VARCHAR2(2047),
  spare1 VARCHAR2(256)
);

CREATE TABLE plsql_profiler_units (
  runid NUMBER REFERENCES plsql_profiler_runs,
  unit_number NUMBER,
  unit_type VARCHAR2(128),
  unit_owner VARCHAR2(128),
  unit_name VARCHAR2(128),
  unit_timestamp DATE,
  total_time NUMBER DEFAULT 0 NOT NULL,
  spare1 NUMBER,
  spare2 NUMBER,
  PRIMARY KEY (runid, unit_number)
);

CREATE TABLE plsql_profiler_data (
  runid NUMBER,
  unit_number NUMBER,
  line# NUMBER NOT NULL,
  total_occur NUMBER,
  total_time NUMBER,
  min_time NUMBER,
  max_time NUMBER,
  spare1 NUMBER,
  spare2 NUMBER,
  spare3 NUMBER,
  spare4 NUMBER,
  PRIMARY KEY (runid, unit_number, line#),
  FOREIGN KEY (runid, unit_number) REFERENCES plsql_profiler_units
);

CREATE SEQUENCE plsql_profiler_runnumber START WITH 1 NOCACHE;
EXIT
