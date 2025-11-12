#!/bin/bash
# Test RLS Status in PostgreSQL

echo "==================================="
echo "Testing RLS Status in PostgreSQL"
echo "==================================="

# Parse POSTGRES_URL from environment or use default
if [ -z "$POSTGRES_URL" ]; then
    echo "❌ POSTGRES_URL not set. Please set it first."
    echo "Example: export POSTGRES_URL='postgresql://user:pass@host:5432/dbname'"
    exit 1
fi

echo "Testing with: $POSTGRES_URL"
echo ""

# Test 1: Check if RLS is enabled on tables
echo "1. Checking if RLS is enabled on retail tables..."
psql "$POSTGRES_URL" -c "
SELECT 
    schemaname, 
    tablename, 
    rowsecurity as rls_enabled
FROM pg_tables 
WHERE schemaname = 'retail' 
ORDER BY tablename;
" 2>&1 | head -20

echo ""
echo "2. Checking RLS policies..."
psql "$POSTGRES_URL" -c "
SELECT 
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd
FROM pg_policies 
WHERE schemaname = 'retail'
ORDER BY tablename, policyname;
" 2>&1 | head -30

echo ""
echo "3. Testing RLS with different user IDs..."

# Test with Head Office (should see all data)
echo "3a. Testing with Head Office user (00000000-0000-0000-0000-000000000000)..."
psql "$POSTGRES_URL" -c "
SELECT set_config('app.current_rls_user_id', '00000000-0000-0000-0000-000000000000', false);
SELECT COUNT(*) as total_orders FROM retail.orders;
" 2>&1

# Test with Seattle user (should see limited data)
echo ""
echo "3b. Testing with Seattle user (f47ac10b-58cc-4372-a567-0e02b2c3d479)..."
psql "$POSTGRES_URL" -c "
SELECT set_config('app.current_rls_user_id', 'f47ac10b-58cc-4372-a567-0e02b2c3d479', false);
SELECT COUNT(*) as seattle_orders FROM retail.orders;
" 2>&1

echo ""
echo "==================================="
echo "RLS Test Complete"
echo "==================================="
