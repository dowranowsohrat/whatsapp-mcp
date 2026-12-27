"""Send a WhatsApp message as a quoted reply (any chat) through the local bridge.
Usage: python wa_reply.py <chat: phone | jid> <message_id | last | ~text> "<reply text>" [media_path]
  message_id : exact id of the message to quote
  last       : newest message in that chat that is not from me
  ~text      : newest message whose content/filename contains text
Quoting an own message works too (pass its id)."""
import sys, json, sqlite3, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
import os
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'whatsapp-bridge', 'store', 'messages.db')
def main():
    chat, ref, text = sys.argv[1], sys.argv[2], sys.argv[3]
    media = sys.argv[4] if len(sys.argv) > 4 else ''
    jid = chat if '@' in chat else chat + '@s.whatsapp.net'
    c = sqlite3.connect(DB, timeout=20)
    q = "select id,sender,content,filename,is_from_me,chat_jid from messages where chat_jid=? "
    if ref == 'last': r = c.execute(q + "and is_from_me=0 order by timestamp desc limit 1", (jid,)).fetchone()
    elif ref.startswith('~'):
        k = '%' + ref[1:] + '%'
        r = c.execute(q + "and (content like ? or filename like ?) order by timestamp desc limit 1", (jid, k, k)).fetchone()
    else: r = c.execute(q + "and id=?", (jid, ref)).fetchone()
    if not r: sys.exit('quoted message not found in ' + jid)
    mid, sender, content, fn, mine, cj = r
    qtext = content or fn or ''
    if mine: part = ''
    elif cj.endswith('@g.us'): part = sender if '@' in sender else sender + '@s.whatsapp.net'
    else: part = cj
    body = {'recipient': jid, 'message': text, 'media_path': media, 'reply_to_id': mid, 'reply_to_sender': part, 'reply_to_text': qtext}
    req = urllib.request.Request('http://127.0.0.1:8080/api/send', json.dumps(body).encode('utf-8'), {'Content-Type': 'application/json'})
    print(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req).read().decode())
main()
