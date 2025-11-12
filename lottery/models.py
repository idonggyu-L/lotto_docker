from django.db import models
from django.contrib.auth.models import User

# Create your models here.

# 로또 추점 정보 저장 테이블
class draw(models.Model):
    round_no = models.AutoField(primary_key=True) # 회차정보
    numbers = models.CharField(max_length=50, blank=True)  # 추첨된 번호 저장
    bonus = models.IntegerField(null=True, blank=True) # 보너스 번호
    date = models.DateField(auto_now_add=True) # 날짜
    is_closed = models.BooleanField(default=False) # 회차 마감 여부

    def __str__(self):
        return f"{self.round_no}회"

# 로또 티켓 정보 저장 테이블
class ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE) # 구매자
    draw = models.ForeignKey(draw, on_delete=models.CASCADE) # 회차
    numbers = models.CharField(max_length=50) # 구매한 번호 저장
    is_auto = models.BooleanField(default=False) # 자동 구매 여부
    purchased_at = models.DateTimeField(auto_now_add=True) # 구매 시간
    matched = models.IntegerField(default=0) # 맞춘 개수
    prize = models.CharField(max_length=20, blank=True) # 당첨 내역

    def __str__(self):
        return f"{self.user.username} - {self.draw.round_no}회"
