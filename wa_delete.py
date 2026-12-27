"""Delete (revoke for everyone) one of MY OWN WhatsApp messages. Only run when the user says so.
Usage: python wa_delete.py <chat: phone | jid> <message_id | last | ~text | lastN>  [--yes]
  last     : my newest message in that chat
  lastN    : my newest N messages (e.g. last3)
  ~text    : my newest message whose text/file name contains text
Without --yes it only lists what would be deleted."""
import sys, json, sqlite3, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
import os
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'whatsapp-bridge', 'store', 'messages.db')
chat, ref = sys.argv[1], sys.argv[2]
yes = '--yes' in sys.argv
jid = chat if '@' in chat else chat + '@s.whatsapp.net'
c = sqlite3.connect(DB, timeout=20)
q = "select id,timestamp,substr(coalesce(nullif(content,''),filename,''),1,60) from messages where chat_jid=? and is_from_me=1 "
if ref.startswith('last'):
    n = int(ref[4:] or 1); rows = c.execute(q + "order by timestamp desc limit ?", (jid, n)).fetchall()
elif ref.startswith('~'):
    k = '%' + ref[1:] + '%'; rows = c.execute(q + "and (content like ? or filename like ?) order by timestamp desc limit 1", (jid, k, k)).fetchall()
else: rows = c.execute(q + "and id=?", (jid, ref)).fetchall()
if not rows: sys.exit('no own message found (only messages sent after 22.12 16:5x are recorded)')
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for mid, ts, txt in rows:
    print(('DELETE ' if yes else 'would delete '), mid, ts[:19], txt)
    if yes:
        req = urllib.request.Request('http://127.0.0.1:8080/api/delete', json.dumps({'chat_jid': jid, 'message_id': mid}).encode(), {'Content-Type': 'application/json'})
        print(op.open(req).read().decode())
