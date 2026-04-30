# doctor/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import User
from .models import Message
from django.utils import timezone

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]

        # 👇 Log
        print(f"🔒 Ulanayotgan foydalanuvchi: {self.user} (ID: {getattr(self.user, 'id', 'None')})")

        if not self.user.is_authenticated:
            await self.close()
            return

        self.other_user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_name = f'chat_{min(self.user.id, int(self.other_user_id))}_{max(self.user.id, int(self.other_user_id))}'
        self.room_group_name = f'chat_{self.room_name}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        if not self.user.is_authenticated:
            await self.send(text_data=json.dumps({'error': '❌ Autentifikatsiya xatosi'}))
            return

        data = json.loads(text_data)
        message = data['message']

        try:
            receiver = await User.objects.aget(id=self.other_user_id)
            timestamp = timezone.now()

            print(f"💾 Xabar saqlanmoqda: {self.user.username} → {receiver.username} : {message}")

            await Message.objects.acreate(
                sender=self.user,
                receiver=receiver,
                message=message,
                timestamp=timestamp
            )

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'username': self.user.username,
                    'timestamp': timestamp.strftime("%Y-%m-%d %H:%M"),
                }
            )
        except Exception as e:
            print("❗Xatolik:", e)
            await self.send(text_data=json.dumps({'error': str(e)}))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'username': event['username'],
            'timestamp': event['timestamp'],
        }))

