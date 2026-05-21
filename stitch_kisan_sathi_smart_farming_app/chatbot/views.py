from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
import uuid

from .models import ChatMessage, ChatSession
from .services import chatbot_service

@login_required(login_url='accounts:login')
def chatbot_home(request):
    context = {'active_page': 'chatbot'}
    return render(request, 'chatbot/home.html', context)


class ChatMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        message = request.data.get("message", "").strip()
        session_id = request.data.get("session_id") or str(uuid.uuid4())

        if not message:
            return Response(
                {"error": "Message cannot be empty"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(message) > 1000:
            return Response(
                {"error": "Message too long. Max 1000 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session, _ = ChatSession.objects.get_or_create(
            session_id=session_id,
            defaults={"farmer": request.user},
        )
        ChatMessage.objects.create(session=session, role="user", content=message)

        result = chatbot_service.get_response(message=message, session_id=session_id)

        ChatMessage.objects.create(
            session=session,
            role="assistant",
            content=result["response"],
        )

        return Response(
            {
                "response": result["response"],
                "session_id": session_id,
                "success": result["success"],
            },
            status=status.HTTP_200_OK,
        )


class ChatHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, session_id):
        try:
            session = ChatSession.objects.get(session_id=session_id, farmer=request.user)
            messages = (
                ChatMessage.objects.filter(session=session)
                .order_by("timestamp")
                .values("role", "content", "timestamp")
            )
            return Response({"messages": list(messages)})
        except ChatSession.DoesNotExist:
            return Response({"messages": []})


class NewSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        session_id = str(uuid.uuid4())
        ChatSession.objects.create(session_id=session_id, farmer=request.user)
        return Response({"session_id": session_id})


class ChatbotStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        is_ready = chatbot_service.client is not None
        return Response(
            {
                "status": "online" if is_ready else "fallback",
                "model": chatbot_service.model if is_ready else "rule-based",
                "message": "Groq AI Ready!" if is_ready else "Check GROQ_API_KEY in .env",
            }
        )
