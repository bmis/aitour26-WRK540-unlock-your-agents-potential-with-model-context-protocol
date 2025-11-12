import asyncio
import asyncpg

async def test_rls():
    conn = await asyncpg.connect(
        host='pg-zava-agent-wks-28102025.postgres.database.azure.com',
        port=5432,
        user='azureuser',
        password='unDrY2Hg7kL3!',
        database='zava',
        ssl='require'
    )
    
    print("Testing RLS...")
    print()
    
    # Test 1: Head Office (should see all)
    await conn.execute("SELECT set_config('app.current_rls_user_id', '00000000-0000-0000-0000-000000000000', false)")
    count = await conn.fetchval("SELECT COUNT(*) FROM retail.orders")
    print(f"Head Office (all stores): {count} orders")
    
    # Test 2: Seattle
    await conn.execute("SELECT set_config('app.current_rls_user_id', 'f47ac10b-58cc-4372-a567-0e02b2c3d479', false)")
    count = await conn.fetchval("SELECT COUNT(*) FROM retail.orders")
    print(f"Seattle: {count} orders (should be ~8991)")
    
    # Test 3: Bellevue
    await conn.execute("SELECT set_config('app.current_rls_user_id', '6ba7b810-9dad-11d1-80b4-00c04fd430c8', false)")
    count = await conn.fetchval("SELECT COUNT(*) FROM retail.orders")
    print(f"Bellevue: {count} orders (should be ~5452)")
    
    await conn.close()

asyncio.run(test_rls())
