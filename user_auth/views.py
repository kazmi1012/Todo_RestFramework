from django.contrib.auth import authenticate
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializer import (
    LoginSerializer,
    RegisterResponseSerializer,
    RegisterSerializer,
    TokenSerializer,
)


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        summary='Create an account and get a token',
        request=RegisterSerializer,
        responses={
            201: RegisterResponseSerializer,
            400: OpenApiResponse(description='Username taken or password too weak'),
        },
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token = Token.objects.create(user=user)
        return Response(
            {'username': user.username, 'token': token.key},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    # LoginSerializer only describes the request in the API docs
    @extend_schema(
        summary='Log in and get a token',
        request=LoginSerializer,
        responses={
            200: TokenSerializer,
            401: OpenApiResponse(description='Wrong username or password'),
        },
    )
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)

        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            return Response({'token': token.key})

        return Response({'Invalid': 'Credential'}, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    @extend_schema(
        summary='Log out and delete your token',
        request=None,
        responses={204: None},
    )
    def post(self, request):
        # Deleting the token means it can no longer be used
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
