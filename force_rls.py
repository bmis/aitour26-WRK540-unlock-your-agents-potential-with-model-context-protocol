import asyncio
import asyncpg

async def force_rls():
    conn = await asyncpg.connect(
        host='pg-zava-agent-wks-28102025.postgres.database.azure.com',
        port=5432,
        user='azureuser',
        password='unDrY2Hg7kL3!',
        database='zava',
        ssl='require'
    )
    
    print("Forcing RLS for table owners...")
    print()
    
    tables = ['customers', 'orders', 'order_items', 'inventory']
    
    for table in tables:
        await conn.execute(f"ALTER TABLE retail.{table} FORCE ROW LEVEL SECURITY;")
        print(f"✓ Forced RLS on retail.{table}")
    
    await conn.close()
    print()
    print("Done! Now testing...")
    
    # Test again
    conn = await asyncpg.connect(
        host='pg-zava-agent-wks-28102025.postgres.database.azure.com',
        port=5432,
        user='azureuser',
        password='unDrY2Hg7kL3!',
        database='zava',
        ssl='require'
    )
    
    # Test Seattle
    await conn.execute("SELECT set_config('app.current_rls_user_id', 'f47ac10b-58cc-4372-a567-0e02b2c3d479', false)")
    count = await conn.fetchval("SELECT COUNT(*) FROM retail.orders")
    print(f"Seattle: {count} orders (should be ~8991)")
    
    # Test Bellevue
    await conn.execute("SELECT set_config('app.current_rls_user_id', '6ba7b810-9dad-11d1-80b4-00c04fd430c8', false)")
    count = await conn.fetchval("SELECT COUNT(*) FROM retail.orders")
    print(f"Bellevue: {count} orders (should be ~5452)")
    
    await conn.close()

asyncio.run(force_rls())
