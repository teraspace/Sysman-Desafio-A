-- Read-only export of profiler rows and compiled source inventory.
SET PAGESIZE 0 LINESIZE 32767 TRIMSPOOL ON FEEDBACK OFF HEADING OFF VERIFY OFF ECHO OFF
ALTER SESSION SET CONTAINER=FREEPDB1;
SELECT 'RUN|' || 'CHAR_BASELINE' || '|' || runid || '|' || run_owner || '|' || run_comment
  FROM char_baseline.plsql_profiler_runs
UNION ALL
SELECT 'RUN|' || 'CHAR_CANDIDATE' || '|' || runid || '|' || run_owner || '|' || run_comment
  FROM char_candidate.plsql_profiler_runs
UNION ALL
SELECT 'OBJECT|' || owner || '|' || object_name || '|' || object_type || '|' || status
  FROM dba_objects
 WHERE owner IN ('CHAR_BASELINE','CHAR_CANDIDATE')
   AND object_type IN ('PACKAGE','PACKAGE BODY','TRIGGER')
UNION ALL
SELECT 'SOURCE|' || owner || '|' || name || '|' || type || '|' || TO_CHAR(COUNT(*),'FM9999990')
  FROM dba_source
 WHERE owner IN ('CHAR_BASELINE','CHAR_CANDIDATE')
 GROUP BY owner,name,type
UNION ALL
SELECT 'DATA|' || 'CHAR_BASELINE' || '|' || u.unit_owner || '|' || u.unit_type || '|' || u.unit_name || '|' || TO_CHAR(d.line#,'FM9999990') || '|' || TO_CHAR(NVL(d.total_occur,0),'FM9999990')
  FROM char_baseline.plsql_profiler_units u
  JOIN char_baseline.plsql_profiler_data d ON d.runid=u.runid AND d.unit_number=u.unit_number
 WHERE u.runid=(SELECT MAX(runid) FROM char_baseline.plsql_profiler_runs)
UNION ALL
SELECT 'DATA|' || 'CHAR_CANDIDATE' || '|' || u.unit_owner || '|' || u.unit_type || '|' || u.unit_name || '|' || TO_CHAR(d.line#,'FM9999990') || '|' || TO_CHAR(NVL(d.total_occur,0),'FM9999990')
  FROM char_candidate.plsql_profiler_units u
  JOIN char_candidate.plsql_profiler_data d ON d.runid=u.runid AND d.unit_number=u.unit_number
 WHERE u.runid=(SELECT MAX(runid) FROM char_candidate.plsql_profiler_runs)
ORDER BY 1;
EXIT
