from django.urls import path

from apps.intelligence.views import (
    AdminDraftPlaytestPoolView,
    AdminReportListResolveView,
    AdminTemplateBatchReviewView,
    AdminTemplateHistoryView,
    AdminTemplateListView,
    AdminTemplateReviewView,
    ClusterResolveView,
    CoverageMatrixView,
    GenerationEstimateView,
    GenerationJobListCreateView,
    QualityOverviewView,
    RetrievalIntelligenceView,
)

urlpatterns = [
    path("coverage-matrix/", CoverageMatrixView.as_view(), name="admin-coverage-matrix"),
    path("retrieval-metrics/", RetrievalIntelligenceView.as_view(), name="admin-retrieval-metrics"),
    path("generation-estimate/", GenerationEstimateView.as_view(), name="admin-generation-estimate"),
    path("clusters/resolve/", ClusterResolveView.as_view(), name="admin-cluster-resolve"),
    path("quality-overview/", QualityOverviewView.as_view(), name="admin-quality-overview"),
    path("generation-jobs/", GenerationJobListCreateView.as_view(), name="admin-generation-jobs"),
    path("templates/", AdminTemplateListView.as_view(), name="admin-templates"),
    path("templates/playtest/", AdminDraftPlaytestPoolView.as_view(), name="admin-templates-playtest"),
    path("templates/batch-review/", AdminTemplateBatchReviewView.as_view(), name="admin-templates-batch-review"),
    path("templates/<uuid:template_id>/review/", AdminTemplateReviewView.as_view(), name="admin-template-review"),
    path("templates/<uuid:template_id>/history/", AdminTemplateHistoryView.as_view(), name="admin-template-history"),
    path("reports/", AdminReportListResolveView.as_view(), name="admin-reports"),
    path("reports/<uuid:report_id>/resolve/", AdminReportListResolveView.as_view(), name="admin-report-resolve"),
]
