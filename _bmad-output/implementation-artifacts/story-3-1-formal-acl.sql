-- Story 3.1 delta. Run only after the W01 runtime-role read-only comparison.
\set ON_ERROR_STOP on
\set VERBOSITY verbose
BEGIN ISOLATION LEVEL READ COMMITTED;
SET LOCAL search_path = pg_catalog;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '10s';
SELECT set_config('story31.expected_missing', :'expected_missing', true) AS reviewed \gset
DO $grant$
DECLARE
    app oid := 'lab_booking_app'::regrole;
    owner_oid oid := 'lab_booking_migrator'::regrole;
    equipment oid := 'public.equipment_equipment'::regclass;
    history oid := 'public.audit_operationhistory'::regclass;
    reviewed text[] := string_to_array(current_setting('story31.expected_missing'), ',');
    missing text[];
    acl_before jsonb;
    acl_after jsonb;
    acl_expected jsonb;
BEGIN
    IF current_database() <> 'lab_booking' OR session_user <> 'lab_booking_migrator'
       OR current_user <> session_user OR host(inet_server_addr()) IS DISTINCT FROM '127.0.0.1'
       OR inet_server_port() IS DISTINCT FROM 5433 OR current_setting('server_version_num') <> '170012'
       OR current_setting('transaction_read_only') <> 'off'
       OR (SELECT count(*) FROM pg_class WHERE oid IN (equipment,history) AND relowner=owner_oid AND relkind='r') <> 2
       OR EXISTS (SELECT 1 FROM pg_roles WHERE oid=app AND
                    (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls))
       OR pg_has_role(app,owner_oid,'USAGE')
       OR EXISTS (SELECT 1 FROM unnest(ARRAY[equipment,history]) AS r(rel)
                  CROSS JOIN unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER','MAINTAIN']) AS p(priv)
                  WHERE has_table_privilege(app,r.rel,p.priv)) THEN
        RAISE EXCEPTION 'Unexpected target or table ACL; no Story 3.1 grant';
    END IF;
    IF EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid IN (equipment,history)
        AND a.attnum>0 AND NOT a.attisdropped AND (
        has_column_privilege(app,a.attrelid,a.attnum,'SELECT WITH GRANT OPTION')
        OR has_column_privilege(app,a.attrelid,a.attnum,'INSERT WITH GRANT OPTION')
        OR has_column_privilege(app,a.attrelid,a.attnum,'UPDATE WITH GRANT OPTION')
        OR has_column_privilege(app,a.attrelid,a.attnum,'REFERENCES')
        OR (a.attrelid=history AND has_column_privilege(app,a.attrelid,a.attnum,'UPDATE'))
        OR (a.attrelid=history AND a.attname='object_type' AND has_column_privilege(app,a.attrelid,a.attnum,'SELECT')))) THEN
        RAISE EXCEPTION 'Unexpected grant option or history access; no Story 3.1 grant';
    END IF;
    SELECT coalesce(array_agg(x.key ORDER BY x.key), ARRAY[]::text[]) INTO missing
    FROM (VALUES ('equipment-update',equipment,'status','UPDATE'),
                 ('history-select',history,'equipment_id','SELECT')) AS x(key,rel,col,priv)
    WHERE NOT has_column_privilege(app,x.rel,x.col,x.priv);
    IF cardinality(missing)=0 OR cardinality(reviewed)<>cardinality(missing)
        OR NOT (reviewed @> missing AND reviewed <@ missing) THEN
        RAISE EXCEPTION 'Missing set differs from readback; inspect again without replaying';
    END IF;
    SELECT coalesce(jsonb_agg(item ORDER BY item),'[]'::jsonb) INTO acl_before FROM (
        SELECT jsonb_build_array(c.oid,'',c.relacl::text) AS item FROM pg_class c WHERE c.oid IN (equipment,history)
        UNION ALL
        SELECT jsonb_build_array(a.attrelid,a.attname,g.grantee,g.grantor,g.privilege_type,g.is_grantable)
        FROM pg_attribute a CROSS JOIN LATERAL aclexplode(a.attacl) g
        WHERE a.attrelid IN (equipment,history) AND a.attnum>0 AND NOT a.attisdropped
    ) x;
    IF 'equipment-update'=ANY(missing) THEN
        GRANT UPDATE (status) ON TABLE public.equipment_equipment TO lab_booking_app;
    END IF;
    IF 'history-select'=ANY(missing) THEN
        GRANT SELECT (equipment_id) ON TABLE public.audit_operationhistory TO lab_booking_app;
    END IF;
    SELECT coalesce(jsonb_agg(item ORDER BY item),'[]'::jsonb) INTO acl_after FROM (
        SELECT jsonb_build_array(c.oid,'',c.relacl::text) AS item FROM pg_class c WHERE c.oid IN (equipment,history)
        UNION ALL
        SELECT jsonb_build_array(a.attrelid,a.attname,g.grantee,g.grantor,g.privilege_type,g.is_grantable)
        FROM pg_attribute a CROSS JOIN LATERAL aclexplode(a.attacl) g
        WHERE a.attrelid IN (equipment,history) AND a.attnum>0 AND NOT a.attisdropped
    ) x;
    SELECT jsonb_agg(item ORDER BY item) INTO acl_expected FROM (
        SELECT value AS item FROM jsonb_array_elements(acl_before)
        UNION ALL
        SELECT jsonb_build_array(equipment,'status',app,owner_oid,'UPDATE',false) WHERE 'equipment-update'=ANY(missing)
        UNION ALL
        SELECT jsonb_build_array(history,'equipment_id',app,owner_oid,'SELECT',false) WHERE 'history-select'=ANY(missing)
    ) x;
    IF acl_after IS DISTINCT FROM acl_expected
       OR NOT has_column_privilege(app,equipment,'status','UPDATE')
       OR NOT has_column_privilege(app,history,'equipment_id','SELECT') THEN
        RAISE EXCEPTION 'ACL was not exactly the approved delta; rolling back';
    END IF;
END
$grant$;
COMMIT;
\echo STORY31_FORMAL_GRANT_COMMITTED
