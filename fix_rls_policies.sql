-- Fix RLS policies by recreating them with proper role assignment

-- Orders table
DROP POLICY IF EXISTS store_manager_orders ON retail.orders;
CREATE POLICY store_manager_orders ON retail.orders 
    FOR ALL 
    TO PUBLIC
    USING (
        (current_setting('app.current_rls_user_id', true) = '00000000-0000-0000-0000-000000000000') 
        OR 
        EXISTS (
            SELECT 1 
            FROM retail.stores s 
            WHERE s.store_id = orders.store_id 
            AND s.rls_user_id::text = current_setting('app.current_rls_user_id', true)
        )
    );

-- Order items table
DROP POLICY IF EXISTS store_manager_order_items ON retail.order_items;
CREATE POLICY store_manager_order_items ON retail.order_items 
    FOR ALL 
    TO PUBLIC
    USING (
        (current_setting('app.current_rls_user_id', true) = '00000000-0000-0000-0000-000000000000') 
        OR 
        EXISTS (
            SELECT 1 
            FROM retail.orders o
            JOIN retail.stores s ON o.store_id = s.store_id
            WHERE o.order_id = order_items.order_id 
            AND s.rls_user_id::text = current_setting('app.current_rls_user_id', true)
        )
    );

-- Inventory table
DROP POLICY IF EXISTS store_manager_inventory ON retail.inventory;
CREATE POLICY store_manager_inventory ON retail.inventory 
    FOR ALL 
    TO PUBLIC
    USING (
        (current_setting('app.current_rls_user_id', true) = '00000000-0000-0000-0000-000000000000') 
        OR 
        EXISTS (
            SELECT 1 
            FROM retail.stores s 
            WHERE s.store_id = inventory.store_id 
            AND s.rls_user_id::text = current_setting('app.current_rls_user_id', true)
        )
    );

-- Customers table
DROP POLICY IF EXISTS store_manager_customers ON retail.customers;
CREATE POLICY store_manager_customers ON retail.customers 
    FOR ALL 
    TO PUBLIC
    USING (
        (current_setting('app.current_rls_user_id', true) = '00000000-0000-0000-0000-000000000000') 
        OR 
        EXISTS (
            SELECT 1 
            FROM retail.orders o
            JOIN retail.stores s ON o.store_id = s.store_id
            WHERE o.customer_id = customers.customer_id 
            AND s.rls_user_id::text = current_setting('app.current_rls_user_id', true)
        )
    );

-- Verify policies are created
SELECT 
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd
FROM pg_policies 
WHERE schemaname = 'retail' 
AND tablename IN ('orders', 'order_items', 'inventory', 'customers')
ORDER BY tablename, policyname;
