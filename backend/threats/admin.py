from django.contrib import admin
from .models import MalwareMetadataRecord, MLModelVersion, PhishingAnalysisRecord, ThreatDetectionEvent

admin.site.register(MLModelVersion)
admin.site.register(ThreatDetectionEvent)
admin.site.register(PhishingAnalysisRecord)
admin.site.register(MalwareMetadataRecord)
