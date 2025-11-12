# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import *
import random
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout
from django.db.models import Count, Q
from django.contrib.auth.models import User


# from django.shortcuts import render, redirect
# from django.contrib.auth.decorators import login_required, user_passes_test
# from django.contrib import messages
# from .models import *
# import random
# from django.contrib.admin.views.decorators import staff_member_required
# from django.contrib.auth import logout
# from django.db.models import Count, Q
# from django.contrib.auth.models import User

# 메인 페이지
def home(request):
    draws = draw.objects.order_by('-round_no')
    return render(request, 'lottery/home.html', {'draws': draws})

# 로그인한 사용자만 접근 가능
@login_required
def buy(request):
    # 추첨 안 된 회차 가져오기 (없으면 새로 생성)
    current_draw = draw.objects.filter(is_closed=False).last()
    if not current_draw:
        current_draw = draw.objects.create(is_closed=False)

    # 구매 버튼 클릭 시
    if request.method == 'POST':
        # 자동 구매 번호 생성
        if 'auto' in request.POST:
            nums = sorted(random.sample(range(1, 46), 6))
        else:
            # 수동 구매 시 숫자리스트 변환
            try:
                nums = [int(x) for x in request.POST.get('numbers').split(',')]
            except Exception:
                messages.error(request, "번호 형식이 잘못되었습니다. 예: 1,5,9,22,33,44")
                return render(request, 'lottery/buy.html', {'draw': current_draw})

        # 티켓 저장
        ticket.objects.create(
            user=request.user,
            draw=current_draw,
            numbers=",".join(map(str, nums)),
            is_auto=('auto' in request.POST)
        )

        messages.success(request, f"{current_draw.round_no}회 로또 구매 완료")
        return redirect('home')

    # 페이지 처음 열릴 때
    return render(request, 'lottery/buy.html', {'draw': current_draw})

# 당첨 확인 페이지
def check(request):
    result = None
    current_draw = None

    if request.method == 'POST':
        round_no = request.POST.get('round')
        numbers_str = request.POST.get('numbers')

        if not round_no:
            messages.error(request, "회차를 입력하세요.")
        else:
            current_draw = draw.objects.filter(round_no=round_no, is_closed=True).first()
            if not current_draw:
                messages.error(request, f"{round_no}회차는 아직 추첨되지 않았습니다.")
            else:
                try:
                    user_nums = set(map(int, numbers_str.split(',')))
                    winning = set(map(int, current_draw.numbers.split(',')))
                    matched = len(user_nums & winning) # 교집합 크기로 맞춘 개수 계산
                    bonus = current_draw.bonus
                    has_bonus = bonus in user_nums
                    tier = None 
                    # 등수 계산
                    if matched == 6: tier = "1등"
                    elif matched == 5 and has_bonus: tier = "2등"
                    elif matched == 5: tier = "3등"
                    elif matched == 4: tier = "4등"
                    elif matched == 3: tier = "5등"
                    else: tier = "낙첨"
                    result = {
                        'round': round_no,
                        'numbers': numbers_str,
                        'winning': current_draw.numbers,
                        'bonus': current_draw.bonus,
                        'tier': tier
                    }
                except Exception:
                    messages.error(request, "번호 입력 형식이 잘못되었습니다. 예: 1,5,9,22,33,44")
    return render(request, 'lottery/check.html', {'result': result, 'draw': current_draw})

# 관리자용 대시보드
# 모든 회차 및 티켓 확인
@user_passes_test(lambda u: u.is_staff)
def dashboard_(request):
    draws = draw.objects.order_by('-round_no')
    tickets = ticket.objects.all()
    return render(request, 'lottery/dashboard.html', {'draws': draws, 'tickets': tickets})

# 로그인한 사용자의 티켓보기
@login_required
def mytickets(request):
    my_tickets = ticket.objects.filter(user=request.user).select_related('draw').order_by('-purchased_at')
    return render(request, 'lottery/mytickets.html', {'tickets': my_tickets})

# 관리자 추첨
@staff_member_required
def draw_lottery_(request):
    latest_draw = draw.objects.filter(is_closed=False).last()
    if not latest_draw:
        messages.warning(request, "현재 추첨 대기 중인 회차가 없습니다.")
        return redirect('dashboard')

    winning_numbers = sorted(random.sample(range(1, 46), 6))
    bonus = random.choice([n for n in range(1, 46) if n not in winning_numbers])

    latest_draw.numbers = ",".join(map(str, winning_numbers))
    latest_draw.bonus = bonus
    latest_draw.is_closed = True
    latest_draw.save()

    # 다음 회차 자동 생성
    next_round = latest_draw.round_no + 1
    draw.objects.create(round_no=next_round, is_closed=False)

    messages.success(request, f"{latest_draw.round_no}회차 추첨 완료 다음 회차({next_round})가 열렸습니다.")
    return redirect('dashboard')

def custom_logout(request):
    logout(request)
    return redirect('home')


def custom_permission_denied_view(request, exception=None):
    return render(request, '403.html', status=403)



@user_passes_test(lambda u: u.is_staff)
def dashboard(request):
    draws = draw.objects.order_by('-round_no')
    tickets_qs = ticket.objects.select_related('draw', 'user')

    # ✔ 총계
    total_tickets = tickets_qs.count()
    total_winners = tickets_qs.filter(
        prize__in=["1등","2등","3등","4등","5등"]
    ).count()

    # ✔ 유저별 집계: ID | 티켓 | 당첨
    users_summary = (
        User.objects
        .annotate(
            ticket_count=Count('ticket'),
            win_count=Count('ticket', filter=Q(ticket__prize__in=["1등","2등","3등","4등","5등"]))
        )
        .order_by('-ticket_count', 'username')
    )

    ctx = {
        'draws': draws,
        'tickets': tickets_qs,
        'total_tickets': total_tickets,
        'total_winners': total_winners,
        'users_summary': users_summary,
    }
    return render(request, 'lottery/dashboard.html', ctx)

@staff_member_required
def draw_lottery(request):
    latest_draw = draw.objects.filter(is_closed=False).last()
    if not latest_draw:
        messages.warning(request, "현재 추첨 대기 중인 회차가 없습니다.")
        return redirect('dashboard')

    winning_numbers = sorted(random.sample(range(1, 46), 6))
    bonus = random.choice([n for n in range(1, 46) if n not in winning_numbers])

    latest_draw.numbers = ",".join(map(str, winning_numbers))
    latest_draw.bonus = bonus
    latest_draw.is_closed = True
    latest_draw.save()

    # 이 회차의 모든 티켓에 대해 matched/prize 갱신
    for t in ticket.objects.filter(draw=latest_draw):
        user_nums = set(map(int, t.numbers.split(',')))
        win_nums = set(winning_numbers)
        m = len(user_nums & win_nums)
        t.matched = m
        if m == 6:
            t.prize = "1등"
        elif m == 5 and bonus in user_nums:
            t.prize = "2등"
        elif m == 5:
            t.prize = "3등"
        elif m == 4:
            t.prize = "4등"
        elif m == 3:
            t.prize = "5등"
        else:
            t.prize = "낙첨"
        t.save()

    # 다음 회차 자동 생성
    next_round = latest_draw.round_no + 1
    draw.objects.create(round_no=next_round, is_closed=False)

    messages.success(request, f"{latest_draw.round_no}회차 추첨 완료! 다음 회차({next_round})가 열렸습니다.")
    return redirect('dashboard')

