#!/bin/bash
# Quick check of RLS policy definition

export POSTGRES_URL='postgresql://azureuser:unDrY2Hg7kL3!@pg-zava-agent-wks-28102025.postgres.database.azure.com:5432/zava?sslmode=require'

echo "Checking RLS policy for orders table..."
psql "$POSTGRES_URL" -c "
SELECT 
    polname as policy_name,
    pg_get_expr(polqual, polrelid) as policy_condition
FROM pg_policy p
JOIN pg_class c ON p.polrelid = c.oid
WHERE c.relname = 'orders' AND c.relnamespace = 'retail'::regnamespace;
" --set ON_ERROR_STOP=1 -q
