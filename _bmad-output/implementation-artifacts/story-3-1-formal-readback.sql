-- Included inside the existing read-only repeatable-read W01 inspector.
SELECT 'equipment_acl|' || json_build_object(
  'owner',pg_get_userbyid(c.relowner), 'role_owns',pg_has_role(c.relowner,'USAGE'),
  'table_effective',(SELECT json_agg(p ORDER BY p) FROM
    unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER','MAINTAIN']) p
    WHERE has_table_privilege(current_user,c.oid,p)),
  'table_acl',c.relacl::text,
  'columns',(SELECT json_agg(json_build_object(
    'column',a.attname, 'select',has_column_privilege(current_user,c.oid,a.attnum,'SELECT'),
    'insert',has_column_privilege(current_user,c.oid,a.attnum,'INSERT'),
    'update',has_column_privilege(current_user,c.oid,a.attnum,'UPDATE'),
    'references',has_column_privilege(current_user,c.oid,a.attnum,'REFERENCES'),
    'grantable',EXISTS(SELECT 1 FROM unnest(ARRAY['SELECT','INSERT','UPDATE','REFERENCES']) p
      WHERE has_column_privilege(current_user,c.oid,a.attnum,p||' WITH GRANT OPTION'))) ORDER BY a.attname)
    FROM pg_attribute a WHERE a.attrelid=c.oid AND a.attnum>0 AND NOT a.attisdropped),
  'explicit',(SELECT coalesce(json_agg(json_build_object('column',a.attname,'grantee',g.grantee,
      'grantor',g.grantor,'privilege',g.privilege_type,'grantable',g.is_grantable)
      ORDER BY a.attname,g.grantee,g.grantor,g.privilege_type),'[]'::json)
    FROM pg_attribute a CROSS JOIN LATERAL aclexplode(a.attacl) g
    WHERE a.attrelid=c.oid AND a.attnum>0 AND NOT a.attisdropped))
FROM pg_class c WHERE c.oid='public.equipment_equipment'::regclass;
SELECT 'migration_ledger|' || json_agg(json_build_array(m.app,m.name) ORDER BY m.app COLLATE "C",m.name COLLATE "C")
FROM public.django_migrations m;
WITH relations AS (
    SELECT c.oid,c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
    WHERE n.nspname='public' AND c.relkind='r'
), checked AS (
    SELECT r.oid,r.relname FROM relations r
    WHERE r.relname IN ('equipment_equipment','audit_operationhistory','django_migrations')
)
SELECT 'table_structure|' || json_build_object(
    'tables',(SELECT json_agg(r.relname ORDER BY r.relname::text COLLATE "C") FROM relations r),
    'columns',(SELECT json_agg(json_build_object('table',r.relname,'name',a.attname,
        'type',format_type(a.atttypid,a.atttypmod),'required',a.attnotnull)
        ORDER BY r.relname::text COLLATE "C",a.attnum)
        FROM checked r JOIN pg_attribute a ON a.attrelid=r.oid WHERE a.attnum>0 AND NOT a.attisdropped),
    'constraints',(SELECT json_agg(json_build_object('table',r.relname,'name',c.conname,'type',c.contype,
        'valid',c.convalidated,'definition',pg_get_constraintdef(c.oid))
        ORDER BY r.relname::text COLLATE "C",c.conname::text COLLATE "C")
        FROM checked r JOIN pg_constraint c ON c.conrelid=r.oid),
    'equipment_fk',EXISTS(SELECT 1 FROM pg_constraint c
        WHERE c.conrelid='public.audit_operationhistory'::regclass
        AND c.confrelid='public.equipment_equipment'::regclass AND c.contype='f' AND c.convalidated
        AND c.conkey=ARRAY(SELECT a.attnum FROM pg_attribute a WHERE a.attrelid=c.conrelid AND a.attname='equipment_id')
        AND c.confkey=ARRAY(SELECT a.attnum FROM pg_attribute a WHERE a.attrelid=c.confrelid AND a.attname='id')));
\if :story31_select
WITH d AS (
    SELECT e.id, EXISTS(SELECT 1 FROM public.audit_operationhistory h WHERE h.equipment_id=e.id) AS has_history
    FROM public.equipment_equipment e
)
SELECT 'device_samples|' || json_build_object(
    'empty',(SELECT id::text FROM d WHERE NOT has_history ORDER BY id LIMIT 1),
    'populated',(SELECT id::text FROM d WHERE has_history ORDER BY id LIMIT 1));
SELECT 'history_equipment_digest|' || json_build_object('count',count(*),
    'digest',encode(sha256(convert_to(coalesce(jsonb_agg(jsonb_build_array(id,equipment_id) ORDER BY id),'[]'::jsonb)::text,'UTF8')),'hex'))
FROM public.audit_operationhistory;
\endif
