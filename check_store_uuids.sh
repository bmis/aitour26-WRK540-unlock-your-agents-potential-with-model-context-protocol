#!/bin/bash
export POSTGRES_URL='postgresql://azureuser:unDrY2Hg7kL3!@pg-zava-agent-wks-28102025.postgres.database.azure.com:5432/zava?sslmode=require'

echo "Checking RLS User IDs in stores table..."
psql "$POSTGRES_URL" -c "SELECT store_id, store_name, rls_user_id, is_online FROM retail.stores ORDER BY store_name;" -q
