#!/bin/bash
export POSTGRES_URL='postgresql://azureuser:unDrY2Hg7kL3!@pg-zava-agent-wks-28102025.postgres.database.azure.com:5432/zava?sslmode=require'

echo "Testing RLS - counting orders by store..."
echo ""
echo "1. Direct count by store_id (without RLS):"
psql "$POSTGRES_URL" -c "SELECT s.store_name, s.rls_user_id, COUNT(o.order_id) as order_count FROM retail.stores s LEFT JOIN retail.orders o ON s.store_id = o.store_id GROUP BY s.store_id, s.store_name, s.rls_user_id ORDER BY s.store_name;" -q

echo ""
echo "2. Setting Seattle RLS context and counting:"
psql "$POSTGRES_URL" -c "
SELECT set_config('app.current_rls_user_id', 'f47ac10b-58cc-4372-a567-0e02b2c3d479', false);
SELECT COUNT(*) as seattle_visible_orders FROM retail.orders;
" -q

echo ""
echo "3. Checking current_setting value:"
psql "$POSTGRES_URL" -c "
SELECT set_config('app.current_rls_user_id', 'f47ac10b-58cc-4372-a567-0e02b2c3d479', false);
SELECT current_setting('app.current_rls_user_id', true) as current_rls_user;
" -q
