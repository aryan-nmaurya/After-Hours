from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.moderation.serializers import ContentReportSerializer


class ReportCreateView(APIView):
    def post(self, request):
        serializer = ContentReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = serializer.save(reporter=request.user)
        return Response(ContentReportSerializer(report).data, status=status.HTTP_201_CREATED)
