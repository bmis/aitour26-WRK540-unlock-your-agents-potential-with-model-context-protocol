import asyncio
import asyncpg

async def check_policy():
    conn = await asyncpg.connect(
        host='pg-zava-agent-wks-28102025.postgres.database.azure.com',
        port=5432,
        user='azureuser',
        password='unDrY2Hg7kL3!',
        database='zava',
        ssl='require'
    )
    
    print("Checking RLS policy details...")
    print()
    
    # Check if RLS is enforced for current user
    result = await conn.fetchrow("""
        SELECT 
            pg_has_role(current_user, 'pg_database_owner', 'member') as is_db_owner,
            (SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user) as bypass_rls
    """)
    print(f"Is DB owner: {result['is_db_owner']}")
    print(f"Bypass RLS: {result['bypass_rls']}")
    print()
    
    # Check policy application
    result = await conn.fetch("""
        SELECT 
            polname,
            polroles::regrole[] as applies_to_roles,
            CASE WHEN polroles = '{0}'::oid[] THEN 'PUBLIC' ELSE 'SPECIFIC ROLES' END as role_type
        FROM pg_policy 
        WHERE polrelid = 'retail.orders'::regclass
    """)
    print("Policy details:")
    for row in result:
        print(f"  Name: {row['polname']}")
        print(f"  Applies to: {row['applies_to_roles']}")
        print(f"  Role type: {row['role_type']}")
    
    await conn.close()

asyncio.run(check_policy())
