-- Read-only fingerprint for the protected Discovery/source objects.
SET PAGESIZE 0 LINESIZE 32767 FEEDBACK OFF HEADING OFF VERIFY OFF ECHO OFF
SET TRIMSPOOL ON TAB OFF
ALTER SESSION SET CONTAINER=FREEPDB1;
SELECT 'PDB|' || SYS_CONTEXT('USERENV', 'CON_NAME') FROM dual;
SELECT 'FIXED_DATE|' || NVL(value, '<NULL>') FROM v$parameter WHERE name='fixed_date';
SELECT 'OBJECT|' || owner || '|' || object_name || '|' || object_type || '|' || status
  FROM dba_objects
 WHERE owner IN ('SRC_OWNER', 'DISCOVERY_CATALOG')
 ORDER BY owner, object_name, object_type;
SELECT 'SOURCE|' || owner || '|' || name || '|' || type || '|' || line || '|' || RTRIM(text, CHR(10))
  FROM dba_source
 WHERE owner IN ('SRC_OWNER', 'DISCOVERY_CATALOG')
 ORDER BY owner, name, type, line;
SELECT 'VIEW|' || owner || '|' || view_name || '|' || REPLACE(text_vc, CHR(10), ' ')
  FROM dba_views
 WHERE owner IN ('SRC_OWNER', 'DISCOVERY_CATALOG')
 ORDER BY owner, view_name;
SELECT 'SYS_PRIV|' || grantee || '|' || privilege || '|' || admin_option
  FROM dba_sys_privs WHERE grantee='DISCOVERY'
 ORDER BY privilege;
SELECT 'ROLE|' || grantee || '|' || granted_role || '|' || admin_option
  FROM dba_role_privs WHERE grantee='DISCOVERY'
 ORDER BY granted_role;
SELECT 'TAB_PRIV|' || grantee || '|' || owner || '|' || table_name || '|' || privilege || '|' || grantable
  FROM dba_tab_privs WHERE grantee='DISCOVERY'
 ORDER BY owner, table_name, privilege;
SELECT 'DEPENDENCY|' || owner || '|' || name || '|' || type || '|' || referenced_owner || '|' || referenced_name
  FROM dba_dependencies
 WHERE owner IN ('SRC_OWNER', 'DISCOVERY_CATALOG')
 ORDER BY owner, name, type, referenced_owner, referenced_name;
SELECT 'TRIGGER|' || owner || '|' || trigger_name || '|' || status || '|' || triggering_event
  FROM dba_triggers
 WHERE owner IN ('SRC_OWNER', 'DISCOVERY_CATALOG')
 ORDER BY owner, trigger_name;
EXIT
