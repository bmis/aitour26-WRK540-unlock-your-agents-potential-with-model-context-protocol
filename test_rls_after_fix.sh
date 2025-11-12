#!/bin/bash
export PGPASSWORD='unDrY2Hg7kL3!'

echo "Testing RLS after removing BYPASSRLS..."
psql "postgresql://azureuser@pg-zava-agent-wks-28102025.postgres.database.azure.com:5432/zava?sslmode=require" <<EOF
SELECT set_config('app.current_rls_user_id', 'f47ac10b-58cc-4372-a567-0e02b2c3d479', false);
SELECT COUNT(*) as seattle_orders FROM retail.orders;
EOF
