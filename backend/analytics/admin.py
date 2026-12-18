from django.contrib import admin
from .models import SecurityRiskSnapshot, UserBehaviorRecord

admin.site.register(UserBehaviorRecord)
admin.site.register(SecurityRiskSnapshot)
