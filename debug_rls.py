import asyncio
import asyncpg

async def debug_rls():
    conn = await asyncpg.connect(
        host='pg-zava-agent-wks-28102025.postgres.database.azure.com',
        port=5432,
        user='azureuser',
        password='unDrY2Hg7kL3!',
        database='zava',
        ssl='require'
    )
    
    print("Debugging RLS...")
    print()
    
    # Set Seattle user
    await conn.execute("SELECT set_config('app.current_rls_user_id', 'f47ac10b-58cc-4372-a567-0e02b2c3d479', false)")
    
    # Check what the setting returns
    result = await conn.fetchrow("""
        SELECT 
            current_setting('app.current_rls_user_id', true) as with_true,
            current_setting('app.current_rls_user_id', false) as with_false
    """)
    print(f"current_setting with true: {result['with_true']}")
    print(f"current_setting with false: {result['with_false']}")
    print()
    
    # Check if policy condition is true
    result = await conn.fetchrow("""
        SELECT 
            current_setting('app.current_rls_user_id', true) = '00000000-0000-0000-0000-000000000000' as is_head_office,
            (current_setting('app.current_rls_user_id', true) = '00000000-0000-0000-0000-000000000000'::text) as is_head_office_cast,
            EXISTS (
                SELECT 1 FROM retail.stores s 
                WHERE s.rls_user_id::text = current_setting('app.current_rls_user_id', true)
            ) as has_matching_store
    """)
    print(f"Is Head Office: {result['is_head_office']}")
    print(f"Is Head Office (cast): {result['is_head_office_cast']}")
    print(f"Has matching store: {result['has_matching_store']}")
    print()
    
    # Check store match directly
    result = await conn.fetchval("""
        SELECT COUNT(*) FROM retail.stores 
        WHERE rls_user_id::text = 'f47ac10b-58cc-4372-a567-0e02b2c3d479'
    """)
    print(f"Stores with Seattle UUID: {result}")
    
    await conn.close()

asyncio.run(debug_rls())
