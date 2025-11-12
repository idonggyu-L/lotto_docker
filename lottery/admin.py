from django.contrib import admin
from .models import draw, ticket
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin


# 회차 관리
@admin.register(draw)
class DrawAdmin(admin.ModelAdmin):
    list_display = ('round_no', 'numbers', 'bonus', 'is_closed', 'date')
    list_filter = ('is_closed', 'date')
    search_fields = ('round_no',)
    ordering = ('-round_no',)


# 티켓 관리

@admin.register(ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'draw', 'numbers', 'is_auto', 'matched', 'prize', 'purchased_at', 'get_status')
    list_filter = ('is_auto', 'draw__is_closed', 'prize')
    search_fields = ('user__username', 'numbers')
    ordering = ('-purchased_at',)

    def get_status(self, obj):
        if obj.prize:
            return obj.prize
        elif not obj.draw.is_closed:
            return "추첨 전"
        else:
            return "낙첨"
    get_status.short_description = "당첨 상태"


# 유저 인라인 표시

class TicketInline(admin.TabularInline):
    model = ticket
    extra = 0
    readonly_fields = ('draw', 'numbers', 'is_auto', 'matched', 'prize', 'purchased_at')


class UserAdmin(BaseUserAdmin):
    inlines = [TicketInline]
    list_display = ('username', 'email', 'get_ticket_count', 'get_winner_count', 'is_staff', 'is_superuser')
    search_fields = ('username', 'email')

    # 구매한 티켓 수
    def get_ticket_count(self, obj):
        return obj.ticket_set.count()
    get_ticket_count.short_description = "구매 티켓 수"

    # 당첨된 티켓 수
    def get_winner_count(self, obj):
        return obj.ticket_set.filter(prize__in=["1등", "2등", "3등", "4등", "5등"]).count()
    get_winner_count.short_description = "당첨 횟수"


# 기존 UserAdmin 교체
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# 관리자 페이지 헤더에 통계 표시
from django.contrib.admin import AdminSite
from django.utils.html import format_html

class CustomAdminSite(AdminSite):
    site_header = "로또 관리자 페이지"
    site_title = "Lotto Admin"
    index_title = "로또 판매 및 당첨 현황"

    def each_context(self, request):
        context = super().each_context(request)

        total_tickets = ticket.objects.count()
        total_winners = ticket.objects.exclude(prize__in=["", "낙첨", None]).count()
        total_draws = draw.objects.count()
        total_users = User.objects.count()

        summary_html = format_html(
            "<div style='padding:12px; background:#f1f3f4; border-radius:8px; margin-bottom:20px;'>"
            "<b>요약 통계</b><br>"
            "총 판매 티켓 수: <b>{}</b><br>"
            "총 당첨자 수: <b>{}</b><br>"
            "전체 회차: <b>{}</b><br>"
            "등록된 사용자: <b>{}</b>"
            "</div>",
            total_tickets, total_winners, total_draws, total_users
        )

        context['custom_dashboard'] = summary_html
        return context


custom_admin_site = CustomAdminSite(name='custom_admin')
custom_admin_site.register(draw, DrawAdmin)
custom_admin_site.register(ticket, TicketAdmin)
custom_admin_site.register(User, UserAdmin)
