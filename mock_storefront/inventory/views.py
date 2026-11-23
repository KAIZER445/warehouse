import hashlib
import hmac
import json
import os

from dotenv import load_dotenv
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializer import InventoryPayloadSerializer

load_dotenv()

SECRET = os.environ["HMAC_SECRET"].encode("utf-8")


class InventoryPosts(APIView):
    def post(self, request):
        request_tag = request.data.get("tag", "")
        raw_books = request.data.get("books")

        books_json = json.dumps(raw_books, sort_keys=True, separators=(",", ":"))

        tag = hmac.new(
            SECRET, books_json.encode("utf-8"), hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(request_tag, tag):
            return Response(
                {"message": "invalid signature"}, status=status.HTTP_400_BAD_REQUEST
            )

        serializer = InventoryPayloadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_201_CREATED)
