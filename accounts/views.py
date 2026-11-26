from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.exceptions import TokenError
from drf_spectacular.utils import extend_schema

from .serializer import RegisterSerializer, LoginSrializer

@extend_schema(
    request=RegisterSerializer,
    responses={201: RegisterSerializer}
)
class RegisterView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({"message" : "User created successfully"}, status=status.HTTP_201_CREATED)

@extend_schema(
    request=LoginSrializer,
    responses={200: LoginSrializer}
)
class LoginView(APIView):

    def post(self, request):
        serializer = LoginSrializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(username=serializer.validated_data["username"], password=serializer.validated_data["password"])
        if user is None:
            return Response({"message" : "invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        refresh = RefreshToken.for_user(user)
        return Response(
            {"refresh" : str(refresh),
             "access" : str(refresh.access_token)}
        )

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        try:
            refresh = request.data.get("refresh")
            if not refresh:
                return Response({"message" : "Refresh token is required"}, status=status.HTTP_400_BAD_REQUEST)
            token = RefreshToken(refresh)
            if int(token["user_id"]) != request.user.id:
                return Response({"message" : "Token does not belong to this user"}, status=status.HTTP_403_FORBIDDEN)
            token.blacklist()

        except TokenError:
            return Response({"message" : "Invalid or expired token"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(status=status.HTTP_205_RESET_CONTENT)

