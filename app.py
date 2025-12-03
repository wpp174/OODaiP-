import eventlet

# 使用eventlet作为异步服务器，必须在导入其他模块之前调用
eventlet.monkey_patch()

from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
import uuid
from config import SERVERS, FIXED_PASSWORD, SECRET_KEY
from openai import OpenAI

# 配置OpenAI客户端
client = OpenAI(
    api_key="sk-htsivdklqcsrqlrvklpjzgabyegmwyrowbvwvphydqpxdbmc",
    base_url="https://api.siliconflow.cn/v1"
)

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
socketio = SocketIO(app, async_mode='eventlet')

# 存储在线用户信息
online_users = {}

@app.route('/')
def index():
    # 如果用户已登录，直接进入聊天室
    if 'username' in session and 'server_id' in session:
        return redirect(url_for('chat'))
    return render_template('login.html', servers=SERVERS)

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    server_id = request.form.get('server_id')
    
    # 验证输入
    if not username or not password or not server_id:
        return jsonify({'success': False, 'message': '请填写完整信息'})
    
    # 验证密码
    if password != FIXED_PASSWORD:
        return jsonify({'success': False, 'message': '密码错误'})
    
    # 保存用户信息到session
    session['username'] = username
    session['server_id'] = server_id
    
    # 为用户生成唯一ID
    user_id = str(uuid.uuid4())
    session['user_id'] = user_id
    
    return jsonify({'success': True, 'redirect': url_for('chat')})

@app.route('/chat')
def chat():
    if 'username' not in session or 'server_id' not in session:
        return redirect(url_for('index'))
    
    return render_template('chat.html', 
                          username=session['username'],
                          server_id=session['server_id'])

@app.route('/logout')
def logout():
    # 移除session中的用户信息
    session.pop('username', None)
    session.pop('server_id', None)
    session.pop('user_id', None)
    return redirect(url_for('index'))

@socketio.on('connect')
def handle_connect():
    print('客户端已连接')

@socketio.on('join_room')
def handle_join_room(data):
    if 'username' in session and 'user_id' in session:
        room = 'main_room'  # 使用单一房间进行群聊
        join_room(room)
        
        # 记录在线用户
        online_users[session['user_id']] = {
            'username': session['username'],
            'server_id': session.get('server_id', '')
        }
        
        # 通知所有人有新用户加入
        emit('user_joined', {
            'username': session['username'],
            'message': f"{session['username']} 加入了聊天室",
            'online_users': list(online_users.values())
        }, broadcast=True)

@socketio.on('send_message')
def handle_send_message(data):
    if 'username' in session and 'user_id' in session:
        message = data.get('message', '')
        room = 'main_room'
        
        # 检查特殊命令（@功能）
        special_commands = ['@音乐一下', '@电影', '@天气', '@新闻', '@小视频']
        response_message = None
        
        # 处理@成小理命令
        if '@成小理' in message:
            # 提取用户的实际问题
            user_question = message.replace('@成小理', '').strip()
            if user_question:
                try:
                    # 使用流式响应调用OpenAI API
                    stream = client.chat.completions.create(
                        model="Qwen/Qwen2.5-Coder-7B-Instruct",
                        messages=[
                            {"role": "system", "content": "你是一名叫成小理的AI助手，帮助用户解决问题。"},
                            {"role": "user", "content": user_question}
                        ],
                        temperature=0.7,
                        stream=True  # 使用流式响应
                    )
                    
                    # 逐块接收响应并发送到客户端
                    full_response = ""
                    for chunk in stream:
                        if chunk.choices[0].delta.content is not None:
                            content_chunk = chunk.choices[0].delta.content
                            full_response += content_chunk
                            # 发送部分响应到客户端
                            emit('new_message', {
                                'username': '成小理',
                                'message': '',
                                'response': content_chunk,
                                'timestamp': eventlet.greenthread.sleep(0),
                                'streaming': True
                            }, room=room)
                    
                    # 发送完整响应结束标记
                    emit('new_message', {
                        'username': '成小理',
                        'message': '',
                        'response': full_response,
                        'timestamp': eventlet.greenthread.sleep(0),
                        'streaming': False
                    }, room=room)
                    
                    # 将完整响应作为消息的回复
                    response_message = full_response
                except Exception as e:
                    response_message = f"[@成小理] 抱歉，我暂时无法回答您的问题。错误：{str(e)}"
                    # 发送错误响应到客户端
                    emit('new_message', {
                        'username': '成小理',
                        'message': '',
                        'response': response_message,
                        'timestamp': eventlet.greenthread.sleep(0),
                        'streaming': False
                    }, room=room)
            else:
                response_message = "[@成小理] 请告诉我您的问题，我来为您解答。"
                # 发送提示消息到客户端
                emit('new_message', {
                    'username': '成小理',
                    'message': '',
                    'response': response_message,
                    'timestamp': eventlet.greenthread.sleep(0),
                    'streaming': False
                }, room=room)
        # 处理@电影命令
        elif '@电影' in message:
            # 提取电影URL
            import re
            url_match = re.search(r'@电影\[(.*?)\]', message)
            if url_match:
                movie_url = url_match.group(1)
                if movie_url:
                    # 构建解析后的URL
                    parse_server = "https://jx.m3u8.tv/jiexi/?url="
                    iframe_src = parse_server + movie_url
                    # 返回iframe信息，让前端创建iframe
                    emit('new_message', {
                        'username': '系统',
                        'message': '',
                        'response': '',
                        'movie_url': iframe_src,
                        'timestamp': eventlet.greenthread.sleep(0)
                    }, room=room)
                    response_message = f"[@电影] 正在播放：{movie_url}"
                else:
                    response_message = "[@电影] 请提供有效的电影URL，格式：@电影[url]"
            else:
                response_message = "[@电影] 格式不正确，请使用：@电影[url]"
        # 处理@音乐一下命令
        elif '@音乐一下' in message:
            # 提取音乐名称
            import re
            import requests
            import json
            music_match = re.search(r'@音乐一下\[(.*?)\]', message)
            if music_match:
                music_name = music_match.group(1)
                if music_name:
                    try:
                        # 调用音乐API
                        api_url = f"https://v2.xxapi.cn/api/kugousearch?music={music_name}"
                        headers = {
                            'User-Agent': 'xiaoxiaoapi/1.0.0',
                            'api-key': '2e422d9863a96c5d'  # 添加API密钥
                        }
                        response = requests.get(api_url, headers=headers, timeout=10)
                        response.raise_for_status()
                        music_data = response.json()
                        
                        if music_data.get('code') == 200 and music_data.get('data'):
                            # 发送音乐数据到客户端
                            emit('new_message', {
                                'username': '系统',
                                'message': '',
                                'response': '',
                                'music_data': music_data['data'],
                                'timestamp': eventlet.greenthread.sleep(0)
                            }, room=room)
                            response_message = f"[@音乐一下] 正在播放：{music_name}"
                        else:
                            response_message = "[@音乐一下] 未找到相关音乐"
                    except Exception as e:
                        response_message = f"[@音乐一下] 搜索失败：{str(e)}"
                else:
                    response_message = "[@音乐一下] 请提供音乐名称，格式：@音乐一下[歌曲名]"
            else:
                response_message = "[@音乐一下] 格式不正确，请使用：@音乐一下[歌曲名]"
        else:
            # 处理其他特殊命令
            for cmd in special_commands:
                if cmd in message:
                    response_message = f"[{cmd}] 功能正在开发中..."
                    break
        
        # 发送消息到房间
        emit('new_message', {
            'username': session['username'],
            'message': message,
            'response': response_message,
            'timestamp': eventlet.greenthread.sleep(0)
        }, room=room)

@socketio.on('disconnect')
def handle_disconnect():
    if 'user_id' in session and session['user_id'] in online_users:
        username = online_users[session['user_id']]['username']
        del online_users[session['user_id']]
        
        # 通知所有人用户离开
        emit('user_left', {
            'username': username,
            'message': f"{username} 离开了聊天室",
            'online_users': list(online_users.values())
        }, broadcast=True)

@socketio.on('get_online_users')
def handle_get_online_users():
    emit('online_users_update', {
        'online_users': list(online_users.values())
    })

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)