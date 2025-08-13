from django.db import models
from django.contrib.auth.models import User
# Create your models here.

# 虚拟数据库设计
# 分类
class Category(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

class Record(models.Model):
    TYPE_CHOICES = (
        ('income', '收入'),
        ('expense', '支出')
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    date = models.DateField()
    note = models.TextField(blank=True)

    def __str__(self):
        return f"{self.type} - {self.amount} - {self.category}"