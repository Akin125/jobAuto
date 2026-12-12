from django.core.exceptions import ValidationError
from django.db.models import Count
from django.http import FileResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from apps.candidates.models import Profile
from apps.documents.generator import make_docx, make_pdf
from .models import Application
from .serializers import ApplicationSerializer, ProfileSerializer


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    serializer = TokenObtainPairSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response(serializer.validated_data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):
    counts = {value: 0 for value, _label in Application.STATUS_CHOICES}
    counts.update({
        item["status"]: item["count"]
        for item in Application.objects.values("status").annotate(count=Count("id"))
    })
    counts["total"] = Application.objects.count()
    return Response(counts)


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def application_detail(request, pk):
    try:
        application = Application.objects.select_related("job").get(pk=pk)
    except Application.DoesNotExist:
        return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "PATCH":
        serializer = ApplicationSerializer(application, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    return Response(ApplicationSerializer(application).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def application_list(request):
    applications = Application.objects.select_related("job").all()
    status_filter = request.query_params.get("status")
    if status_filter:
        valid_statuses = {value for value, _label in Application.STATUS_CHOICES}
        if status_filter not in valid_statuses:
            return Response({"detail": "Unknown status"}, status=status.HTTP_400_BAD_REQUEST)
        applications = applications.filter(status=status_filter)
    applications = applications.order_by("-match_score", "-created_at")
    return Response(ApplicationSerializer(applications, many=True).data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def change_status(request, pk):
    try:
        application = Application.objects.select_related("job").get(pk=pk)
    except Application.DoesNotExist:
        return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
    new_status = request.data.get("status")
    valid_statuses = {value for value, _label in Application.STATUS_CHOICES}
    if new_status not in valid_statuses:
        return Response({"detail": "Unknown status"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        application.change_status(new_status)
    except ValidationError:
        return Response(
            {"detail": f"Cannot change status from {application.status} to {new_status}"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response(ApplicationSerializer(application).data)


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAuthenticated])
def profile(request):
    current_profile = Profile.objects.first()
    if request.method == "GET":
        if not current_profile:
            return Response({})
        return Response(ProfileSerializer(current_profile).data)
    if not current_profile:
        current_profile = Profile(name=request.user.username)
    serializer = ProfileSerializer(
        current_profile,
        data=request.data,
        partial=request.method == "PATCH",
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def download_document(request, pk, document_type):
    try:
        application = Application.objects.select_related("job").get(pk=pk)
    except Application.DoesNotExist:
        return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
    if document_type not in {"cv.docx", "cv.pdf", "cover-letter.pdf"}:
        return Response({"detail": "Unknown document type"}, status=status.HTTP_404_NOT_FOUND)
    if document_type == "cv.docx":
        content = make_docx(application.cv_text)
        return FileResponse(
            iter([content]),
            as_attachment=True,
            filename=f"{application.job.company}-CV.docx",
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    if document_type == "cv.pdf":
        content = make_pdf(application.cv_text, "Curriculum Vitae")
        filename = f"{application.job.company}-CV.pdf"
    else:
        content = make_pdf(application.cover_letter, "Cover Letter")
        filename = f"{application.job.company}-Cover-Letter.pdf"
    return FileResponse(
        iter([content]),
        as_attachment=True,
        filename=filename,
        content_type="application/pdf",
    )
