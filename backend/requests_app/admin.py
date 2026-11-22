from django.contrib import admin
from .models import ControlSequence, Notification, ReplacementRequest, StatusHistory


class StatusHistoryInline(admin.TabularInline):
    model = StatusHistory
    extra = 0
    readonly_fields = ('changed_by', 'from_status', 'to_status', 'remarks', 'created_at')


@admin.register(ReplacementRequest)
class ReplacementRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'status', 'control_number', 'department_endorsed', 'created_at')
    list_filter = ('status', 'department_endorsed', 'loss_type')
    search_fields = ('student__username', 'student__student_id', 'control_number')
    readonly_fields = ('control_number', 'created_at', 'updated_at')
    inlines = (StatusHistoryInline,)


admin.site.register((ControlSequence, Notification, StatusHistory))
