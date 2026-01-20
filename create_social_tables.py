"""
Create X (Twitter) and Facebook tables in Supabase
"""

from supabase import create_client
import backend_config

# Connect to Supabase
supabase = create_client(backend_config.SUPABASE_URL, backend_config.SUPABASE_SERVICE_KEY)

# We need to use direct SQL for DDL operations
# Supabase Python client doesn't support CREATE TABLE directly
# So we'll use the REST API with rpc or handle it via the dashboard

# For now, let's check what tables exist
print("Checking existing tables...")

# Try to query posts table to confirm connection
try:
    result = supabase.table("posts").select("*").limit(1).execute()
    print(f"✓ 'posts' table exists - {len(result.data)} sample rows")
except Exception as e:
    print(f"✗ Error with posts table: {e}")

# Try to query x_posts table
try:
    result = supabase.table("x_posts").select("*").limit(1).execute()
    print(f"✓ 'x_posts' table exists - {len(result.data)} sample rows")
except Exception as e:
    print(f"✗ 'x_posts' table needs to be created")

# Try to query facebook_posts table
try:
    result = supabase.table("facebook_posts").select("*").limit(1).execute()
    print(f"✓ 'facebook_posts' table exists - {len(result.data)} sample rows")
except Exception as e:
    print(f"✗ 'facebook_posts' table needs to be created")

print("""
================================================================================
To create the tables, run this SQL in Supabase SQL Editor:
================================================================================

-- X (Twitter) Posts Table
CREATE TABLE IF NOT EXISTS x_posts (
    id BIGSERIAL PRIMARY KEY,
    post_id TEXT UNIQUE NOT NULL,
    keyword TEXT NOT NULL,
    username TEXT,
    display_name TEXT,
    text TEXT,
    likes INTEGER DEFAULT 0,
    retweets INTEGER DEFAULT 0,
    replies INTEGER DEFAULT 0,
    post_url TEXT,
    created_at TIMESTAMPTZ,
    scraped_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE x_posts ENABLE ROW LEVEL SECURITY;

-- Allow public read access
CREATE POLICY "Allow public read access on x_posts" ON x_posts
    FOR SELECT USING (true);

-- Allow service role full access
CREATE POLICY "Allow service role full access on x_posts" ON x_posts
    FOR ALL USING (true);

-- Create index for faster keyword searches
CREATE INDEX IF NOT EXISTS idx_x_posts_keyword ON x_posts(keyword);

--------------------------------------------------------------------------------

-- Facebook Posts Table
CREATE TABLE IF NOT EXISTS facebook_posts (
    id BIGSERIAL PRIMARY KEY,
    post_id TEXT UNIQUE NOT NULL,
    keyword TEXT NOT NULL,
    page_name TEXT,
    text TEXT,
    likes INTEGER DEFAULT 0,
    comments_count INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    post_url TEXT,
    created_at TIMESTAMPTZ,
    scraped_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE facebook_posts ENABLE ROW LEVEL SECURITY;

-- Allow public read access
CREATE POLICY "Allow public read access on facebook_posts" ON facebook_posts
    FOR SELECT USING (true);

-- Allow service role full access
CREATE POLICY "Allow service role full access on facebook_posts" ON facebook_posts
    FOR ALL USING (true);

-- Create index for faster keyword searches
CREATE INDEX IF NOT EXISTS idx_facebook_posts_keyword ON facebook_posts(keyword);

================================================================================
""")
