import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        user = self.scope['user']
        if user.is_anonymous:
            await self.close()
            return

        self.other_user_id = self.scope['url_route']['kwargs']['user_id']
        self.user = user

        # create a unique room for this pair
        ids = sorted([self.user.id, int(self.other_user_id)])
        self.room_name = f'chat_{ids[0]}_{ids[1]}'

        await self.channel_layer.group_add(self.room_name, self.channel_name)
        await self.update_online_status(True)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_name'):
            await self.channel_layer.group_discard(self.room_name, self.channel_name)
        if hasattr(self, 'user') and not self.user.is_anonymous:
            await self.update_online_status(False)

    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type', 'chat_message')

        if msg_type == 'mark_read':
            await self.mark_messages_read()
            await self.channel_layer.group_send(self.room_name, {
                'type': 'read_receipt',
                'reader_id': self.user.id,
            })
            return

        if msg_type == 'typing':
            await self.channel_layer.group_send(self.room_name, {
                'type': 'typing_indicator',
                'sender_id': self.user.id,
                'is_typing': data.get('is_typing', False),
            })
            return

        if msg_type == 'delete_message':
            message_id = data.get('message_id')
            deleted = await self.delete_message(message_id)
            if deleted:
                await self.channel_layer.group_send(self.room_name, {
                    'type': 'message_deleted',
                    'message_id': message_id,
                    'deleted_by': self.user.id,
                })
            return

        message_text = data.get('message', '').strip()
        if not message_text:
            return

        msg = await self.save_message(message_text)

        await self.channel_layer.group_send(self.room_name, {
            'type': 'chat_message',
            'message': message_text,
            'sender_id': self.user.id,
            'sender_username': self.user.username,
            'timestamp': timezone.localtime(msg.timestamp).strftime('%b %d, %Y %I:%M %p'),
            'message_id': msg.id,
        })

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': event['message'],
            'sender_id': event['sender_id'],
            'sender_username': event['sender_username'],
            'timestamp': event['timestamp'],
            'message_id': event['message_id'],
        }))

    async def read_receipt(self, event):
        await self.send(text_data=json.dumps({
            'type': 'read_receipt',
            'reader_id': event['reader_id'],
        }))

    async def typing_indicator(self, event):
        # Don't send typing indicator back to the person who is typing
        if event['sender_id'] != self.user.id:
            await self.send(text_data=json.dumps({
                'type': 'typing',
                'sender_id': event['sender_id'],
                'is_typing': event['is_typing'],
            }))

    async def message_deleted(self, event):
        await self.send(text_data=json.dumps({
            'type': 'message_deleted',
            'message_id': event['message_id'],
            'deleted_by': event['deleted_by'],
        }))

    @database_sync_to_async
    def save_message(self, content):
        from .models import Message, CustomUser
        receiver = CustomUser.objects.get(id=self.other_user_id)
        return Message.objects.create(
            sender=self.user,
            receiver=receiver,
            content=content,
        )

    @database_sync_to_async
    def delete_message(self, message_id):
        from .models import Message
        try:
            msg = Message.objects.get(id=message_id, sender=self.user)
            msg.delete()
            return True
        except Message.DoesNotExist:
            return False

    @database_sync_to_async
    def mark_messages_read(self):
        from .models import Message
        Message.objects.filter(
            sender_id=self.other_user_id,
            receiver=self.user,
            is_read=False
        ).update(is_read=True)

    @database_sync_to_async
    def update_online_status(self, is_online):
        from .models import CustomUser
        CustomUser.objects.filter(id=self.user.id).update(
            is_online=is_online, last_seen=timezone.now()
        )
