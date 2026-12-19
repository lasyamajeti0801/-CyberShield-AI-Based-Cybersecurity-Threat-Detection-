from django.contrib import admin
from .models import IncidentNote, IncidentTimelineEvent, SecurityIncident

admin.site.register(SecurityIncident)
admin.site.register(IncidentNote)
admin.site.register(IncidentTimelineEvent)
