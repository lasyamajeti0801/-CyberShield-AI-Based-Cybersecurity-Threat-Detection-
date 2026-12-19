from django.contrib import admin
from .models import DatasetRecord, NetworkTrafficLog

admin.site.register(NetworkTrafficLog)
admin.site.register(DatasetRecord)
