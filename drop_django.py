import django
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Graduation.settings")
django.setup()

from django.contrib.auth.models import User

User.objects.all().delete()
print("用户数据已全部删除")
