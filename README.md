# YOUR LINKS

Your own custom link service!

Store your links and corresponding URLs. Share as custom links. Enable or disable when needed. Change the underlying URLs without breaking your shared link.

![Architecture Diagram](image.png)

## Setting Up

This part is "**WHAT YOU DO**". For the other part refer .

### Checks

- [x] Python 3.12 installed
- [x] SQLite3 installed
- [x] [Upstash](https://upstash.com/) account
- [x] [Cloudflare](https://cloudflare.com) account

### Commands to Run

Kindly run the equivalent commands for different systems. Those given here are mainly for Windows and Bash.

- Clone the repo and go to the project folder
- Virtual environment setup for Python

```bash
python3.12 -m venv .venv
pip install -r requirements.txt
```

- SQLite3 Database Setup

```bash
sqlite3
```

You must in something like:

```bash
SQLite version ...
Enter ".help" for usage hints.
Connected to a transient in-memory database.
Use ".open FILENAME" to reopen on a persistent database.
sqlite> TYPE HERE...
```

Continue the below commands inside `sqlite>`

```sql
.open links.db

CREATE TABLE links (
  id TEXT PRIMARY KEY, 
  url TEXT NOT NULL, 
  description TEXT, 
  enabled BOOLEAN NOT NULL DEFAULT 1,
  action TEXT DEFAULT 'SET' CHECK (action IN ('SET', 'DEL') OR action IS NULL)
);

CREATE TRIGGER links_change_action_on_update AFTER UPDATE ON links
FOR EACH ROW WHEN new.id = old.id 
  AND (old.action IS NULL OR old.action = 'DEL')
  AND new.action NOT IN ('DEL', 'SET')
BEGIN
  UPDATE links SET action = 'SET' WHERE id = new.id;
END;

CREATE INDEX idx_sync_pending ON links(action) WHERE action IS NOT NULL;
```

