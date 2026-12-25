from datetime import datetime
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# قائمة لتخزين الرسائل في الذاكرة
messages = []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>الشات العالمي</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        body {
            background-color: #050505;
            color: #ffffff;
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        /* شاشة الدخول */
        #login-screen {
            background-color: #111111;
            border: 1px solid #00a884;
            padding: 35px 25px;
            border-radius: 15px;
            width: 90%;
            max-width: 380px;
            text-align: center;
            box-shadow: 0 0 20px rgba(0, 168, 132, 0.2);
        }

        #login-screen h1 {
            color: #00a884;
            margin-bottom: 10px;
            font-size: 26px;
        }

        #login-screen p {
            color: #aaaaaa;
            margin-bottom: 25px;
            font-size: 14px;
        }

        #username-input {
            width: 100%;
            padding: 12px 15px;
            border-radius: 8px;
            border: 1px solid #222;
            background-color: #0a0a0a;
            color: #fff;
            font-size: 16px;
            margin-bottom: 20px;
            outline: none;
            text-align: center;
        }

        #username-input:focus {
            border-color: #00a884;
        }

        .btn-enter {
            width: 100%;
            padding: 12px;
            border-radius: 8px;
            border: none;
            background-color: #00a884;
            color: #000;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: 0.2s;
        }

        .btn-enter:hover {
            background-color: #02c299;
        }

        /* شاشة الشات */
        #chat-screen {
            display: none;
            flex-direction: column;
            width: 100%;
            max-width: 600px;
            height: 100vh;
            background-color: #0b0b0b;
            border-left: 1px solid #1a1a1a;
            border-right: 1px solid #1a1a1a;
        }

        /* الهيدر */
        .chat-header {
            background-color: #111111;
            padding: 15px 20px;
            border-bottom: 2px solid #00a884;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .chat-header h2 {
            color: #00a884;
            font-size: 18px;
        }

        .chat-header span {
            font-size: 12px;
            color: #aaa;
        }

        /* منطقة الرسائل */
        #messages-container {
            flex: 1;
            padding: 20px 15px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 12px;
            background-image: radial-gradient(#1a1a1a 1px, transparent 1px);
            background-size: 20px 20px;
        }

        .message-bubble {
            max-width: 78%;
            padding: 10px 14px;
            border-radius: 12px;
            position: relative;
            word-wrap: break-word;
            line-height: 1.4;
        }

        /* رسائلي أنا */
        .my-message {
            align-self: flex-start;
            background-color: #005c4b;
            color: #ffffff;
            border-top-right-radius: 2px;
        }

        /* رسائل الآخرين */
        .other-message {
            align-self: flex-end;
            background-color: #1a1a1a;
            color: #ffffff;
            border: 1px solid #262626;
            border-top-left-radius: 2px;
        }

        .msg-sender {
            font-size: 12px;
            font-weight: bold;
            color: #00e676;
            margin-bottom: 4px;
            display: block;
        }

        .my-message .msg-sender {
            color: #a7f3d0;
        }

        .msg-text {
            font-size: 15px;
        }

        .msg-time {
            font-size: 10px;
            color: rgba(255, 255, 255, 0.6);
            text-align: left;
            margin-top: 5px;
            display: block;
        }

        /* شريط الإرسال */
        .chat-input-area {
            background-color: #111111;
            padding: 12px 15px;
            display: flex;
            gap: 10px;
            border-top: 1px solid #222;
        }

        #message-input {
            flex: 1;
            padding: 12px 16px;
            border-radius: 25px;
            border: 1px solid #2a2a2a;
            background-color: #050505;
            color: #fff;
            font-size: 15px;
            outline: none;
        }

        #message-input:focus {
            border-color: #00a884;
        }

        #send-btn {
            background-color: #00a884;
            color: #000;
            border: none;
            width: 48px;
            height: 48px;
            border-radius: 50%;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
            display: flex;
            justify-content: center;
            align-items: center;
            transition: 0.2s;
        }

        #send-btn:hover {
            background-color: #02c299;
        }

        /* تخصيص السكرول */
        #messages-container::-webkit-scrollbar {
            width: 6px;
        }
        #messages-container::-webkit-scrollbar-thumb {
            background-color: #00a884;
            border-radius: 10px;
        }
    </style>
</head>
<body>

    <!-- شاشة إدخال الاسم -->
    <div id="login-screen">
        <h1>الشات العالمي</h1>
        <p>اكتب اسمك عشان تخش المحادثة مع الناس</p>
        <input type="text" id="username-input" placeholder="اكتب اسمك هنا..." maxlength="20" autocomplete="off">
        <button class="btn-enter" onclick="enterChat()">دخول الشات</button>
    </div>

    <!-- شاشة الشات -->
    <div id="chat-screen">
        <div class="chat-header">
            <div>
                <h2>الشات العالمي</h2>
                <span id="current-user-label"></span>
            </div>
            <button onclick="logout()" style="background:#1a1a1a; color:#00a884; border:1px solid #00a884; padding:5px 10px; border-radius:6px; cursor:pointer; font-size:12px;">تغيير الاسم</button>
        </div>

        <div id="messages-container"></div>

        <div class="chat-input-area">
            <input type="text" id="message-input" placeholder="اكتب رسالتك..." autocomplete="off">
            <button id="send-btn" onclick="sendMessage()">➤</button>
        </div>
    </div>

    <script>
        let currentUser = localStorage.getItem('global_chat_username') || '';
        let lastMessageCount = 0;

        window.onload = () => {
            if (currentUser) {
                showChatScreen();
            }
        };

        document.getElementById('username-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') enterChat();
        });

        document.getElementById('message-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });

        function enterChat() {
            const input = document.getElementById('username-input').value.trim();
            if (!input) {
                alert('يا غالي اكتب اسمك أول!');
                return;
            }
            currentUser = input;
            localStorage.setItem('global_chat_username', currentUser);
            showChatScreen();
        }

        function showChatScreen() {
            document.getElementById('login-screen').style.display = 'none';
            document.getElementById('chat-screen').style.display = 'flex';
            document.getElementById('current-user-label').innerText = 'متصل باسم: ' + currentUser;
            loadMessages();
            setInterval(loadMessages, 2000); // تحديث تلقائي كل ثانيتين
        }

        function logout() {
            localStorage.removeItem('global_chat_username');
            location.reload();
        }

        async function loadMessages() {
            try {
                const res = await fetch('/api/messages');
                const data = await res.json();
                
                if (data.length !== lastMessageCount) {
                    const container = document.getElementById('messages-container');
                    container.innerHTML = '';

                    data.forEach(msg => {
                        const div = document.createElement('div');
                        const isMe = msg.user === currentUser;
                        div.className = 'message-bubble ' + (isMe ? 'my-message' : 'other-message');

                        const sender = document.createElement('span');
                        sender.className = 'msg-sender';
                        sender.textContent = msg.user;

                        const text = document.createElement('div');
                        text.className = 'msg-text';
                        text.textContent = msg.text;

                        const time = document.createElement('span');
                        time.className = 'msg-time';
                        time.textContent = msg.time;

                        div.appendChild(sender);
                        div.appendChild(text);
                        div.appendChild(time);
                        container.appendChild(div);
                    });

                    container.scrollTop = container.scrollHeight;
                    lastMessageCount = data.length;
                }
            } catch (err) {
                console.error('خطأ في جلب الرسائل:', err);
            }
        }

        async function sendMessage() {
            const input = document.getElementById('message-input');
            const text = input.value.trim();
            if (!text) return;

            input.value = '';
            try {
                await fetch('/api/send', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ user: currentUser, text: text })
                });
                loadMessages();
            } catch (err) {
                console.error('خطأ في إرسال الرسالة:', err);
            }
        }
    </script>
</body>
</html>
"""


@app.route("/")
def index():
  return render_template_string(HTML_TEMPLATE)


@app.route("/api/messages", methods=["GET"])
def get_messages():
  return jsonify(messages)


@app.route("/api/send", methods=["POST"])
def send_message():
  data = request.get_json()
  user = str(data.get("user", "")).strip()
  text = str(data.get("text", "")).strip()

  if user and text:
    messages.append({
        "user": user[:20],
        "text": text,
        "time": datetime.now().strftime("%I:%M %p"),
    })
    return jsonify({"status": "ok"})
  return jsonify({"status": "error"}), 400


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=5000, debug=True)
