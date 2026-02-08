import os
import sys
import sqlite3
from dotenv import load_dotenv
from upstash_redis import Redis
from typing import Dict, List, Tuple

load_dotenv('.env')

redis = Redis.from_env()

db_path = "links.db"

local_conn = sqlite3.connect(db_path)
cursor = local_conn.cursor()

# ====================
# SYNC FUNCTION
# ====================

def sync_row(row: Dict) -> Tuple[bool, str]:
  """
  Input: row from local DB where action is NOT NULL
  Return: success and message
  Syncs single row
  """

  try:
    id_ = row['id']
    action = row['action']

    if action == 'SET':
      # Use HSET
      redis.hset(
        f"link:{id_}",
        values={
          'url': row['url'],
          'enabled': str(row['enabled'])
        }
      )
      
      # Update local DB -> Change action to null
      cursor.execute("UPDATE links SET action = NULL where id = ?", (id_,))

      return True, "Synced successfully"
    
    elif action == 'DEL':
      redis.delete(f"link:{id_}")

      # Update local DB -> Remove row from local DB
      cursor.execute("DELETE FROM links WHERE id = ?", (id_,))

      return True, "Deleted successfully"

  except Exception as e:
    return False, f"Failed | {str(e)}"

  return False, "Unknown action"


# ====================
# MAIN SYNC
# ====================

print(" Starting Sync...")

pending_rows = cursor.execute("""
  SELECT id, url, description, enabled, action
  FROM links
  WHERE action IS NOT NULL;
""").fetchall()

if not pending_rows:
  print("NO pending rows. Local DB and Cloud REDIS are in SYNC.")
  local_conn.close()
  exit(0)

success_id_list = []
failed_id_list = []

for row in pending_rows:
  row_dict = dict(zip(['id', 'url', 'description', 'enabled', 'action'], row))
  print(row_dict)

  success, message = sync_row(row_dict)
  if success:
    success_id_list.append([row_dict['id'], message])
  else:
    failed_id_list.append([row_dict['id'], message])
    
  print(f"{row_dict['id']}, {message}")

local_conn.commit()
local_conn.close()

print("="*20)
print("Summary")
print("="*20)

print("\n\n")

print(f"""===== SUCCESS =====
Success Count: {len(success_id_list)}
Success IDs: """)
if len(success_id_list):
  for ele in success_id_list:
    print(ele)

print("\n\n")

print(f"""===== FAILED =====
Failed Count: {len(failed_id_list)}
Failed IDs: """)
if len(failed_id_list):
  for ele in failed_id_list:
    print(ele)
