-- Read-only checks for schema isolation and global Discovery boundaries.
SET PAGESIZE 0 LINESIZE 32767 TRIMSPOOL ON FEEDBACK OFF HEADING OFF VERIFY OFF ECHO OFF
ALTER SESSION SET CONTAINER=FREEPDB1;
SELECT 'FIXED_DATE|' || NVL(value, '<NULL>') FROM v$parameter WHERE name='fixed_date';
SELECT 'CROSS_DEPENDENCIES|' || TO_CHAR(COUNT(*))
  FROM dba_dependencies
 WHERE (owner IN ('CHAR_BASELINE','CHAR_CANDIDATE') AND referenced_owner IN ('SRC_OWNER','DISCOVERY_CATALOG'))
    OR (referenced_owner IN ('CHAR_BASELINE','CHAR_CANDIDATE') AND owner IN ('SRC_OWNER','DISCOVERY_CATALOG'));
SELECT 'CROSS_GRANTS|' || TO_CHAR(COUNT(*))
  FROM dba_tab_privs
 WHERE (grantee IN ('CHAR_BASELINE','CHAR_CANDIDATE') AND owner IN ('SRC_OWNER','DISCOVERY_CATALOG','DISCOVERY'))
    OR (grantor IN ('CHAR_BASELINE','CHAR_CANDIDATE') AND grantee IN ('SRC_OWNER','DISCOVERY_CATALOG','DISCOVERY'));
SELECT 'CROSS_SYNONYMS|' || TO_CHAR(COUNT(*))
  FROM dba_synonyms
 WHERE owner IN ('CHAR_BASELINE','CHAR_CANDIDATE','PUBLIC')
   AND table_owner IN ('CHAR_BASELINE','CHAR_CANDIDATE','SRC_OWNER','DISCOVERY_CATALOG');
SELECT 'DB_LINKS|' || TO_CHAR(COUNT(*)) FROM dba_db_links WHERE owner IN ('CHAR_BASELINE','CHAR_CANDIDATE');
SELECT 'DATABASE_TRIGGERS|' || TO_CHAR(COUNT(*)) FROM dba_triggers WHERE base_object_type='DATABASE';
SELECT 'ROLES|' || grantee || '|' || granted_role
  FROM dba_role_privs WHERE grantee IN ('CHAR_BASELINE','CHAR_CANDIDATE')
 ORDER BY grantee, granted_role;
SELECT 'SYSTEM_GRANT|' || grantee || '|' || privilege
  FROM dba_sys_privs WHERE grantee IN ('CHAR_BASELINE','CHAR_CANDIDATE')
 ORDER BY grantee, privilege;
SELECT 'OBJECT|' || owner || '|' || object_name || '|' || object_type || '|' || status
  FROM dba_objects
 WHERE owner IN ('CHAR_BASELINE','CHAR_CANDIDATE')
 ORDER BY owner, object_type, object_name;
SELECT 'DISCOVERY_GRANT|' || grantee || '|' || owner || '|' || table_name || '|' || privilege
  FROM dba_tab_privs
 WHERE grantee='DISCOVERY' AND owner IN ('SRC_OWNER','DISCOVERY_CATALOG')
 ORDER BY owner, table_name, privilege;
EXIT
